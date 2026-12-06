import pytest
from marketingevolution.core import Policy,population
from marketingevolution.research import choose_parallel,study,train_team
from marketingevolution.graph import Graph
from marketingevolution.model import semantic_retrieve,cosine
from marketingevolution.offline_eval import evaluate_csv
from marketingevolution.adobe_extended import journeys

def test_parallel():
    p=choose_parallel(population(1,300),1)
    assert isinstance(p,Policy)
def test_study():
    report=study(n=300,generations=1,workers=1)
    assert report["synthetic"] and not report["live_activation"]
    assert len(report["history"])==1
def test_team():
    assert train_team(1,100)["synthetic"]
def test_semantic():
    class Mock:
        def embed(self,texts):return [[1.,0.] for _ in texts]
    graph=Graph([{"id":"x","baseline":"a","candidate":"b","status":"pending"}])
    assert semantic_retrieve(graph,"experiment:x","policy",Mock())
    assert cosine([1,0],[0,1])==0
def test_csv(tmp_path):
    p=tmp_path/"counts.csv";p.write_text("arm,n,conversions\ncontrol,1000,100\ntreatment,1000,150\n")
    assert evaluate_csv(p)["absolute_lift"]==pytest.approx(.05)
    p.write_text("arm,n,conversions,email\ncontrol,1000,100,x\n")
    with pytest.raises(ValueError):evaluate_csv(p)
def test_adobe(monkeypatch):
    for name in ("AEP_TOKEN","AEP_API_KEY","AEP_ORG_ID","AEP_SANDBOX"):monkeypatch.setenv(name,"test")
    def fake(url,headers):
        assert url=="https://platform.adobe.io/ajo/journey?pageSize=5"
        return {"results":[{"id":"j1","name":"Test","status":"Draft"}]}
    monkeypatch.setattr("marketingevolution.adobe_extended._read",fake)
    assert journeys()[0]["id"]=="j1"
def test_tenants(tmp_path,monkeypatch):
    import json
    from fastapi.testclient import TestClient
    from marketingevolution.tenants import create_tenant_app
    config={"a":{"reader":"a"*32,"operator":"b"*32},"b":{"reader":"c"*32,"operator":"d"*32}}
    monkeypatch.setenv("ME_TENANTS_JSON",json.dumps(config));monkeypatch.setenv("ME_TENANT_ROOT",str(tmp_path))
    client=TestClient(create_tenant_app())
    assert client.get("/tenants/a/v1/active",headers={"Authorization":"Bearer "+"a"*32}).status_code==200
    assert client.get("/tenants/b/v1/active",headers={"Authorization":"Bearer "+"a"*32}).status_code==401
    assert (tmp_path/"a.db").exists() and (tmp_path/"b.db").exists()

def test_model_only():
    class Mock:
        def propose(self,baseline,metrics):
            return Policy(.25,"web","education",2,True)
    report=study(n=300,generations=1,workers=1,model=Mock(),model_only=True)
    assert report["history"][0]["proposal_source"]=="model"
def test_evidence(tmp_path):
    from marketingevolution.store import Store
    from marketingevolution.evidence import build_graph
    store=Store(tmp_path/"graph.db")
    e=store.evolve(300)
    rows=build_graph(store).retrieve("experiment:"+e["id"],"threshold")
    assert any("threshold" in row["text"] for row in rows)
