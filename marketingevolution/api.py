"""Role-authenticated single-deployment HTTP control plane."""
import os
from secrets import compare_digest
from threading import BoundedSemaphore
from dataclasses import asdict
from fastapi import FastAPI,Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from pydantic import BaseModel,Field
from .store import Store,Conflict
from .core import population,evaluate,plan
from .evidence import build_graph
class Study(BaseModel):
    n:int=Field(1000,ge=300,le=5000,strict=True)
class Promotion(BaseModel):
    expected_baseline:str=Field(pattern=r"^[0-9a-f]{64}$")

def create_app(store=None,reader=None,operator=None):
    store=store or Store(os.environ.get("ME_DB","marketing.db"))
    reader=reader or os.environ.get("ME_READ_TOKEN","")
    operator=operator or os.environ.get("ME_OPERATOR_TOKEN","")
    if min(len(reader),len(operator))<32 or reader==operator or not reader.isascii() or not operator.isascii():
        raise RuntimeError("distinct ASCII read/operator tokens of at least 32 characters required")
    app=FastAPI(title="MarketingEvolution OS",version="0.2.0")
    bearer=HTTPBearer(auto_error=False);slots=BoundedSemaphore(1)
    def role(c:HTTPAuthorizationCredentials|None=Depends(bearer)):
        token=c.credentials if c else ""
        if not token.isascii(): raise HTTPException(401,"unauthorized")
        if compare_digest(token,operator):return "operator"
        if compare_digest(token,reader):return "reader"
        raise HTTPException(401,"unauthorized")
    def admin(r=Depends(role)):
        if r!="operator":raise HTTPException(403,"operator required")
    def call(fn,*args):
        try:return fn(*args)
        except KeyError:raise HTTPException(404,"not found")
        except Conflict as e:raise HTTPException(409,str(e))
        except ValueError as e:raise HTTPException(422,str(e))
    @app.get("/healthz")
    def health():return {"status":"ok"}
    @app.get("/v1/active",dependencies=[Depends(role)])
    def active():
        p=store.active();return {"id":p.id,"policy":asdict(p)}
    @app.get("/v1/history",dependencies=[Depends(role)])
    def history():return store.history()
    @app.get("/v1/experiments/{eid}",dependencies=[Depends(role)])
    def experiment(eid:str):return call(store.get,eid)
    @app.post("/v1/experiments",dependencies=[Depends(admin)])
    def evolve(study:Study):
        if not slots.acquire(blocking=False):raise HTTPException(429,"experiment already running")
        try:return call(store.evolve,study.n)
        finally:slots.release()
    @app.post("/v1/experiments/{eid}/promote",dependencies=[Depends(admin)])
    def promote(eid:str,body:Promotion):return call(store.promote,eid,body.expected_baseline)
    @app.post("/v1/experiments/{eid}/rollback",dependencies=[Depends(admin)])
    def rollback(eid:str):return call(store.rollback,eid)
    @app.get("/v1/simulate",dependencies=[Depends(role)])
    def simulate():
        p=store.active();people=population(42,500);m,_=evaluate(p,people)
        return {"synthetic":True,"metrics":m,"example_plan":plan(p,people[0])}
    @app.get("/v1/evidence",dependencies=[Depends(role)])
    def evidence(root:str,question:str="policy"):
        return call(build_graph(store).retrieve,root,question)
    @app.get("/v1/audit/verify",dependencies=[Depends(admin)])
    def verify():return {"valid":store.verify()}
    return app
