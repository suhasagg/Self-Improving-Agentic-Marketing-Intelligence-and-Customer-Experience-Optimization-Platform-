"""Bounded experience graph with lexical evidence retrieval."""
from collections import defaultdict,deque
import re
from .core import digest
class Graph:
    def __init__(self,history):
        self.nodes={};self.edges=defaultdict(set)
        for e in history[:100]:
            exp="experiment:"+e["id"];self.nodes[exp]="experiment "+e["status"]
            for role in ("baseline","candidate"):
                p="policy:"+e[role];self.nodes[p]="policy "+e[role]
                self.edges[exp].add((role,p));self.edges[p].add(("experiment",exp))
    def retrieve(self,root,question,hops=2,limit=20):
        if not 0<=hops<=3 or not 1<=limit<=50 or len(question)>1000: raise ValueError("bounds")
        if root not in self.nodes: return []
        todo=deque([(root,0)]);seen={root};records=[]
        terms=set(re.findall(r"\w+",question.lower()))
        while todo and len(records)<200:
            n,d=todo.popleft();content=self.nodes[n]
            score=len(terms & set(re.findall(r"\w+",content.lower())))
            records.append({"id":n,"text":content,"score":score,"hops":d,"sha256":digest([n,content])})
            if d<hops:
                for _,m in sorted(self.edges[n]):
                    if m not in seen:seen.add(m);todo.append((m,d+1))
        return sorted(records,key=lambda r:(-r["score"],r["hops"],r["id"]))[:limit]
