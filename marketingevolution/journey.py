"""Multi-period synthetic journeys and independent aggregate randomized analysis."""
from dataclasses import dataclass, replace
import math, random
from .core import Policy, population, decide, outcome, SEGMENTS, digest

def simulate(policy:Policy,seed:int,n:int=1000,days:int=7,budget:float=40.0):
    """No external activation. Stops contacts at total spend and per-person cap."""
    if type(days) is not int or not 1<=days<=30 or not 100<=n<=5000:
        raise ValueError("invalid study bounds")
    if not isinstance(budget,(int,float)) or not math.isfinite(budget) or not 0<=budget<=100000:
        raise ValueError("invalid budget")
    people=population(seed,n);r=random.Random(seed ^ 0xA3E5)
    state={c.id:{"converted":False,"contacts":0} for c in people}
    spend=0.;conversions=0; timeline=[]
    cohort={s:{"n":0,"converted":0,"contacts":0} for s in SEGMENTS}
    for c in people:cohort[c.segment]["n"]+=1
    from .core import COST
    for day in range(1,days+1):
        daily={"day":day,"contacts":0,"conversions":0,"spend":0.}
        # Shuffle ordering to avoid a persistent allocation advantage by record ID.
        for idx in r.sample(range(n),n):
            c=people[idx]; st=state[c.id]
            draw=r.random()
            if st["converted"]:continue
            current=replace(c,u=draw,fatigue=c.fatigue+st["contacts"])
            d=decide(policy,current)
            if d.channel and spend+COST[d.channel]>budget+1e-9:
                from .core import Decision
                d=Decision(None,None,"campaign budget cap")
            conv,cost,_=outcome(current,d)
            if d.channel:
                st["contacts"]+=1;daily["contacts"]+=1;cohort[c.segment]["contacts"]+=1
            spend+=cost;daily["spend"]+=cost
            if conv:
                st["converted"]=True;conversions+=1;daily["conversions"]+=1;cohort[c.segment]["converted"]+=1
        timeline.append(daily)
    return {"synthetic":True,"policy_id":policy.id,"seed":seed,"population":n,"days":days,
            "budget":budget,"spend":spend,"unique_conversions":conversions,
            "conversion_rate":conversions/n,"net_value":12*conversions-spend,
            "timeline":timeline,"cohorts":cohort}

def randomized_trial(control_n:int,control_conversions:int,treatment_n:int,treatment_conversions:int):
    """Aggregate two-arm randomized experiment estimate; design assumptions external."""
    for n,k in [(control_n,control_conversions),(treatment_n,treatment_conversions)]:
        if type(n) is not int or type(k) is not int or not 100<=n<=100000000 or not 0<=k<=n:
            raise ValueError("invalid randomized arm counts")
    a=control_conversions/control_n;b=treatment_conversions/treatment_n
    effect=b-a
    se=math.sqrt(a*(1-a)/control_n+b*(1-b)/treatment_n)
    # Normal approximation is unsuitable when successes or failures are sparse.
    adequate=min(control_conversions,control_n-control_conversions,treatment_conversions,treatment_n-treatment_conversions)>=10
    return {"control_rate":a,"treatment_rate":b,"absolute_lift":effect,
            "relative_lift":effect/a if a else None,
            "approx_95_interval":[effect-1.96*se,effect+1.96*se] if adequate else None,
            "adequate_normal_approximation":adequate,"assumptions":["random assignment",
                "independent units","fixed horizon","no uncorrected repeated testing"],
            "causal_validity_verified":False}

def main():
    import argparse,json
    from .store import Store
    p=argparse.ArgumentParser();p.add_argument("--db",default="marketing.db")
    sub=p.add_subparsers(dest="command",required=True)
    j=sub.add_parser("simulate");j.add_argument("--seed",type=int,default=42)
    j.add_argument("--n",type=int,default=1000);j.add_argument("--days",type=int,default=7)
    j.add_argument("--budget",type=float,default=40.)
    a=sub.add_parser("trial")
    for key in ("control_n","control_conversions","treatment_n","treatment_conversions"):
        a.add_argument(key,type=int)
    args=p.parse_args()
    if args.command=="simulate":
        result=simulate(Store(args.db).active(),args.seed,args.n,args.days,args.budget)
    else:
        result=randomized_trial(args.control_n,args.control_conversions,args.treatment_n,args.treatment_conversions)
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
