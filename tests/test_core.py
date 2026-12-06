import pytest
from marketingevolution.core import *
from marketingevolution.store import Store,Conflict
from marketingevolution.graph import Graph
def test_consent():
    c=Customer("x","active",.99,0,False,CHANNELS,.5)
    assert decide(Policy(),c).channel is None
    c=Customer("x","active",.99,0,True,("web",),.5)
    assert decide(Policy(),c).channel is None
def test_repeatable():
    people=population(10,300)
    assert people==population(10,300)
    p=search(Policy(),people)
    assert evaluate(p,people)[0]["violations"]==0
    assert not gate(p,p,people)["passed"]
    assert len(list(policies()))==144
    with pytest.raises(ValueError):Policy(max_contacts=5)
def test_registry(tmp_path):
    s=Store(tmp_path/"test.db");e=s.evolve(800)
    assert s.verify() and e["report"]["synthetic"]
    assert e["status"] in ("pending","rejected")
    with pytest.raises(Conflict):s.promote(e["id"],"0"*64)
    if e["status"]=="pending":
        assert s.promote(e["id"],e["baseline"])["status"]=="promoted"
        assert s.active().id==e["candidate"]
        assert s.rollback(e["id"])["status"]=="rolled_back"
        assert s.active().id==e["baseline"]
    assert s.verify()
    assert Graph(s.history()).retrieve("experiment:"+e["id"],"policy")
def test_api_auth(tmp_path):
    from fastapi.testclient import TestClient
    from marketingevolution.api import create_app
    c=TestClient(create_app(Store(tmp_path/"api.db"),"r"*32,"o"*32))
    assert c.get("/healthz").status_code==200
    assert c.get("/v1/active").status_code==401
    assert c.get("/v1/active",headers={"Authorization":"Bearer "+"r"*32}).status_code==200
    assert c.post("/v1/experiments",json={"n":300},headers={"Authorization":"Bearer "+"r"*32}).status_code==403
