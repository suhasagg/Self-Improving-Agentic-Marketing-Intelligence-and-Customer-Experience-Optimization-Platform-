"""Retrieve actual local policy and experiment evidence, with optional semantic ranking."""
import argparse,json
from .store import Store
from .graph import Graph
from .model import Model,semantic_retrieve

def build_graph(store):
    history=store.history(100)
    graph=Graph(history)
    for e in history:
        report=store.get(e["id"])["report"]
        exp="experiment:"+e["id"]
        graph.nodes[exp]=("experiment "+e["status"]+" synthetic paired net value delta "+
            str(round(report["paired_delta"],6))+" lower bound "+str(round(report["approx_95_lower"],6))+
            " reasons "+", ".join(report["reasons"]))[:1000]
        for role in ("baseline","candidate"):
            graph.nodes["policy:"+e[role]]=("marketing policy "+
                json.dumps(report[role+"_policy"],sort_keys=True))[:1000]
    return graph

def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="marketing.db")
    p.add_argument("--root",required=True);p.add_argument("--question",required=True)
    p.add_argument("--semantic",action="store_true")
    p.add_argument("--confirm-network",action="store_true")
    args=p.parse_args()
    if args.semantic and not args.confirm_network:p.error("semantic mode requires explicit network confirmation")
    g=build_graph(Store(args.db))
    rows=semantic_retrieve(g,args.root,args.question,Model()) if args.semantic else g.retrieve(args.root,args.question)
    print(json.dumps({"mode":"semantic" if args.semantic else "lexical","synthetic_evidence":True,"results":rows},indent=2))
if __name__=="__main__":main()
