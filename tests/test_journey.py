import pytest
from marketingevolution.core import Policy
from marketingevolution.journey import simulate,randomized_trial
from marketingevolution.dashboard import render
from marketingevolution.store import Store
def test_journey_budget():
    m=simulate(Policy(),42,300,5,1.)
    assert m==simulate(Policy(),42,300,5,1.)
    assert m["spend"]<=1.00000001
    assert m["unique_conversions"]<=m["population"]
    assert sum(d["conversions"] for d in m["timeline"])==m["unique_conversions"]
    assert simulate(Policy(),42,300,5,0.)["spend"]==0
def test_trial():
    r=randomized_trial(1000,100,1000,150)
    assert r["absolute_lift"]==pytest.approx(.05)
    assert r["approx_95_interval"][0]>0
    assert not r["causal_validity_verified"]
    assert randomized_trial(100,0,100,1)["approx_95_interval"] is None
    with pytest.raises(ValueError):randomized_trial(100,101,100,10)
def test_dashboard(tmp_path):
    text=render(Store(tmp_path/"demo.db"))
    assert "Synthetic research dashboard" in text
    assert "<script" not in text
