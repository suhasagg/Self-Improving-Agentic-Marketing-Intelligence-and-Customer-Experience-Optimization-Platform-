"""Transactional version registry, release approvals and audit chain."""
from contextlib import contextmanager
from dataclasses import asdict
import json
import secrets
import sqlite3
import time
from .core import Policy,canonical,digest,population,search,gate

SCHEMA = """
CREATE TABLE IF NOT EXISTS policies(id TEXT PRIMARY KEY,body TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS active(singleton INTEGER PRIMARY KEY CHECK(singleton=1),id TEXT NOT NULL REFERENCES policies(id));
CREATE TABLE IF NOT EXISTS experiments(id TEXT PRIMARY KEY,baseline TEXT NOT NULL REFERENCES policies(id),candidate TEXT NOT NULL REFERENCES policies(id),report TEXT NOT NULL,created INTEGER NOT NULL,status TEXT NOT NULL CHECK(status IN ('pending','rejected','promoted','rolled_back')));
CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT,action TEXT NOT NULL,ref TEXT NOT NULL,at INTEGER NOT NULL,prev TEXT NOT NULL,hash TEXT NOT NULL);
"""
class Conflict(ValueError): pass
class Store:
    def __init__(self,path):
        self.path=str(path)
        with self.tx() as db:
            # Each statement is executed within the transaction.
            for stmt in SCHEMA.strip().split(";"):
                if stmt.strip(): db.execute(stmt)
            p=Policy()
            db.execute("INSERT OR IGNORE INTO policies VALUES (?,?)",(p.id,canonical(asdict(p))))
            db.execute("INSERT OR IGNORE INTO active VALUES (1,?)",(p.id,))
    @contextmanager
    def tx(self):
        db=sqlite3.connect(self.path,timeout=10,isolation_level=None)
        db.row_factory=sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally: db.close()
    def _active(self,db):
        r=db.execute("SELECT p.body FROM policies p JOIN active a ON p.id=a.id").fetchone()
        return Policy(**json.loads(r[0]))
    def active(self):
        with self.tx() as db: return self._active(db)
    def _audit(self,db,action,ref):
        row=db.execute("SELECT hash FROM audit ORDER BY seq DESC LIMIT 1").fetchone()
        prev=row[0] if row else "0"*64;at=time.time_ns()
        db.execute("INSERT INTO audit(action,ref,at,prev,hash) VALUES (?,?,?,?,?)",
                   (action,ref,at,prev,digest([action,ref,at,prev])))
    def evolve(self,n=1000):
        if type(n) is not int or not 300<=n<=5000: raise ValueError("n must be 300..5000")
        baseline=self.active()
        train_seed=secrets.randbits(64); hold_seed=secrets.randbits(64)
        candidate=search(baseline,population(train_seed,n))
        report=gate(baseline,candidate,population(hold_seed,n))
        report.update({"train_seed":train_seed,"holdout_seed":hold_seed,
                       "seed_digest":digest([train_seed,hold_seed]),"n":n,
                       "baseline_policy":asdict(baseline),"candidate_policy":asdict(candidate)})
        eid=secrets.token_hex(16)
        with self.tx() as db:
            if self._active(db).id!=baseline.id: raise Conflict("baseline changed")
            count=db.execute("SELECT count(*) FROM experiments WHERE baseline=?",(baseline.id,)).fetchone()[0]
            if count>=3: raise Conflict("maximum three studies per baseline")
            db.execute("INSERT OR IGNORE INTO policies VALUES (?,?)",(candidate.id,canonical(asdict(candidate))))
            db.execute("INSERT INTO experiments VALUES (?,?,?,?,?,?)",
                (eid,baseline.id,candidate.id,canonical(report),time.time_ns(),"pending" if report["passed"] else "rejected"))
            self._audit(db,"evaluate",eid)
        return self.get(eid)
    def get(self,eid):
        with self.tx() as db:
            row=db.execute("SELECT * FROM experiments WHERE id=?",(eid,)).fetchone()
            if not row: raise KeyError(eid)
            d=dict(row);d["report"]=json.loads(d["report"]);return d
    def promote(self,eid,expected):
        with self.tx() as db:
            row=db.execute("SELECT * FROM experiments WHERE id=?",(eid,)).fetchone()
            if not row: raise KeyError(eid)
            if row["status"]!="pending" or not json.loads(row["report"])["passed"]:
                raise Conflict("not eligible for promotion")
            if self._active(db).id!=expected or row["baseline"]!=expected:
                raise Conflict("stale baseline")
            db.execute("UPDATE active SET id=? WHERE singleton=1",(row["candidate"],))
            db.execute("UPDATE experiments SET status='promoted' WHERE id=?",(eid,))
            self._audit(db,"promote",eid)
        return self.get(eid)
    def rollback(self,eid):
        with self.tx() as db:
            row=db.execute("SELECT * FROM experiments WHERE id=?",(eid,)).fetchone()
            if not row: raise KeyError(eid)
            last=db.execute("SELECT action,ref FROM audit WHERE action IN ('promote','rollback') ORDER BY seq DESC LIMIT 1").fetchone()
            if row["status"]!="promoted" or self._active(db).id!=row["candidate"] or not last or tuple(last)!=("promote",eid):
                raise Conflict("only latest active promotion can roll back")
            db.execute("UPDATE active SET id=? WHERE singleton=1",(row["baseline"],))
            db.execute("UPDATE experiments SET status='rolled_back' WHERE id=?",(eid,))
            self._audit(db,"rollback",eid)
        return self.get(eid)
    def history(self,limit=50):
        if not 1<=limit<=100: raise ValueError("limit")
        with self.tx() as db:
            return [dict(r) for r in db.execute("SELECT id,baseline,candidate,status,created FROM experiments ORDER BY created DESC LIMIT ?",(limit,))]
    def verify(self):
        with self.tx() as db:
            prev="0"*64
            for r in db.execute("SELECT * FROM audit ORDER BY seq"):
                if r["prev"]!=prev or r["hash"]!=digest([r["action"],r["ref"],r["at"],prev]): return False
                prev=r["hash"]
            return True
