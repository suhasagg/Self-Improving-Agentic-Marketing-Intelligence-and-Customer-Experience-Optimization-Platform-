"""Bounded offline multi-generation learning; fixed evaluation and no deployment."""
from dataclasses import asdict
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import math,random,time,json,argparse
from .core import Policy, population, evaluate, gate, policies, decide, outcome
from .model import Model

def _score(args):
    p,people=args
    return p,evaluate(p,people)[0]

def choose_parallel(people,workers=2,backend="process"):
    if type(workers) is not int or not 1<=workers<=8:raise ValueError("worker bounds")
    if len(people)>5000:raise ValueError("population cap")
    catalog=list(policies())
    if backend=="process":
        with ProcessPoolExecutor(max_workers=workers) as pool:
            rows=list(pool.map(_score,((p,people) for p in catalog),chunksize=8))
    elif backend=="ray":
        import ray
        if not ray.is_initialized():raise RuntimeError("initialize an authorized Ray cluster explicitly")
        shared=ray.put(people)
        # One wave per configured worker count; bounded submitted tasks.
        @ray.remote(num_cpus=1)
        def batch(chunk,customers):
            return [_score((p,customers)) for p in chunk]
        rows=[]
        for i in range(0,len(catalog),workers*8):
            jobs=[batch.remote(catalog[j:j+8],shared) for j in range(i,min(i+workers*8,len(catalog)),8)]
            try: rows.extend(x for group in ray.get(jobs,timeout=120) for x in group)
            except Exception:
                for job in jobs:ray.cancel(job,force=False)
                raise
    else:raise ValueError("unknown backend")
    eligible=[(p,m) for p,m in rows if m["violations"]==0 and m["contact_rate"]<=.65]
    if not eligible:return Policy()
    return max(eligible,key=lambda pair:(pair[1]["net_per_customer"],pair[0].id))[0]

def study(n=1000,generations=3,seed=123,workers=2,model=None,backend="process",model_only=False):
    """Automatic selection only inside a synthetic offline experiment; never promotes Store."""
    if type(n) is not int or not 300<=n<=5000 or type(generations) is not int or not 1<=generations<=5:
        raise ValueError("study bounds")
    if model_only and model is None:raise ValueError("model-only requires explicit model")
    r=random.Random(seed);baseline=Policy();history=[]
    # Fresh independently seeded samples per generation; publicly reproducible.
    for i in range(generations):
        train_seed=r.getrandbits(64);hold_seed=r.getrandbits(64)
        train=population(train_seed,n)
        candidate=baseline if model_only else choose_parallel(train,workers,backend)
        source="baseline" if model_only else "catalog"
        if model is not None:
            proposal=model.propose(baseline,evaluate(baseline,train)[0])
            pm,_=evaluate(proposal,train);cm,_=evaluate(candidate,train)
            if pm["violations"]==0 and pm["contact_rate"]<=.65 and (model_only or pm["net_per_customer"]>cm["net_per_customer"]):
                candidate=proposal;source="model"
        report=gate(baseline,candidate,population(hold_seed,n))
        entry={"generation":i+1,"train_seed":train_seed,"holdout_seed":hold_seed,
               "baseline_policy":asdict(baseline),"candidate_policy":asdict(candidate),
               "proposal_source":source,"report":report}
        if report["passed"]:baseline=candidate
        history.append(entry)
        # Stop if no improvement. Never repeatedly retest same rejected candidate.
        if not report["passed"]:break
    return {"synthetic":True,"live_activation":False,"algorithm":"fixed policy catalog with optional model proposal",
            "final_policy":asdict(baseline),"history":history}

# Three cooperating tabular agents choose channel, creative and contact threshold.
# Training uses fully synthetic customers; all decisions pass the fixed eligibility function.
ACTIONS=(("email","push","web"),("benefit","education","reminder"),(.25,.4,.55,.7))
def train_team(seed=21,episodes=3000):
    if type(episodes) is not int or not 100<=episodes<=20000:raise ValueError("episode bound")
    r=random.Random(seed);q=[[0.]*len(a) for a in ACTIONS];counts=[[0]*len(a) for a in ACTIONS]
    for c in population(seed,episodes):
        idx=[r.randrange(len(a)) if r.random()<.15 else max(range(len(a)),key=lambda j:table[j]) for a,table in zip(ACTIONS,q)]
        ch,cr,t=(ACTIONS[i][j] for i,j in enumerate(idx))
        p=Policy(t,ch,cr,2,False)
        d=decide(p,c);_,_,reward=outcome(c,d)
        for i,j in enumerate(idx):
            counts[i][j]+=1;q[i][j]+=(reward-q[i][j])/counts[i][j]
    ch,cr,t=(a[max(range(len(a)),key=lambda j:table[j])] for a,table in zip(ACTIONS,q))
    p=Policy(t,ch,cr,2,False)
    return {"synthetic":True,"method":"cooperative independent tabular bandit (one-step RL)",
            "policy":asdict(p),"action_counts":counts,"q":q,
            "holdout":gate(Policy(),p,population(seed^0xACE,1000))}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--n",type=int,default=1000);p.add_argument("--generations",type=int,default=3)
    p.add_argument("--workers",type=int,default=2);p.add_argument("--seed",type=int,default=123)
    p.add_argument("--allow-network",action="store_true");p.add_argument("--ray",action="store_true")
    p.add_argument("--team",action="store_true")
    p.add_argument("--model-only",action="store_true")
    a=p.parse_args()
    if a.model_only and not a.allow_network:p.error("--model-only requires --allow-network")
    if a.ray:
        import ray
        ray.init(address="auto")
    result=train_team(a.seed) if a.team else study(a.n,a.generations,a.seed,a.workers,Model() if a.allow_network else None,"ray" if a.ray else "process",a.model_only)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
