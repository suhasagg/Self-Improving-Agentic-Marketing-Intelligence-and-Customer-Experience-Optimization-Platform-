import argparse,json
from dataclasses import asdict
from .store import Store
from .core import evaluate,population
from .adobe import datasets
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="marketing.db")
    sub=p.add_subparsers(dest="command",required=True)
    s=sub.add_parser("evolve");s.add_argument("--n",type=int,default=1000)
    s=sub.add_parser("promote");s.add_argument("id");s.add_argument("baseline")
    s=sub.add_parser("rollback");s.add_argument("id")
    for name in ("active","history","simulate","verify","adobe-catalog"):sub.add_parser(name)
    a=p.parse_args()
    if a.command=="adobe-catalog":result=datasets()
    else:
        st=Store(a.db)
        if a.command=="evolve":result=st.evolve(a.n)
        elif a.command=="promote":result=st.promote(a.id,a.baseline)
        elif a.command=="rollback":result=st.rollback(a.id)
        elif a.command=="active":
            policy=st.active();result={"id":policy.id,"policy":asdict(policy)}
        elif a.command=="history":result=st.history()
        elif a.command=="verify":result={"valid":st.verify()}
        else:result={"synthetic":True,"metrics":evaluate(st.active(),population(42,1000))[0]}
    print(json.dumps(result,indent=2,allow_nan=False))
if __name__=="__main__":main()
