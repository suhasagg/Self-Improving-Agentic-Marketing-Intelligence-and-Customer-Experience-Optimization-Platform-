"""Explicit opt-in OpenAI API proposals and embeddings; synthetic data only."""
from dataclasses import asdict
import os,json,math
from urllib.request import Request,build_opener
from .adobe import NoRedirect
from .core import Policy

class Model:
    def __init__(self,token=None,chat=None,embedding=None):
        self.token=token or os.environ["OPENAI_API_KEY"]
        self.chat=chat or os.environ.get("ME_CHAT_MODEL","gpt-4.1-mini")
        self.embedding=embedding or os.environ.get("ME_EMBED_MODEL","text-embedding-3-small")
    def _post(self,path,body):
        req=Request("https://api.openai.com/v1/"+path,data=json.dumps(body,allow_nan=False).encode(),
                    headers={"Authorization":"Bearer "+self.token,"Content-Type":"application/json"},method="POST")
        with build_opener(NoRedirect()).open(req,timeout=30) as r:
            data=r.read(4_000_001)
            if len(data)>4_000_000:raise ValueError("model response exceeds bound")
        return json.loads(data)
    def propose(self,baseline,training_metrics):
        # Only aggregate synthetic evidence; no customer records or arbitrary tool actions.
        keys=("net_per_customer","contact_rate","conversion_rate","violations")
        evidence={k:training_metrics[k] for k in keys}
        schema={"type":"object","properties":{
            "threshold":{"type":"number","enum":[.25,.4,.55,.7]},
            "channel":{"type":"string","enum":["email","push","web"]},
            "creative":{"type":"string","enum":["benefit","education","reminder"]},
            "max_contacts":{"type":"integer","enum":[1,2]},
            "personalized":{"type":"boolean"}},
            "required":["threshold","channel","creative","max_contacts","personalized"],"additionalProperties":False}
        body=self._post("chat/completions",{"model":self.chat,"messages":[
            {"role":"system","content":"Propose one policy for a synthetic marketing simulator. Respect consent, contact limits and cost; no external actions."},
            {"role":"user","content":json.dumps({"baseline":asdict(baseline),"training":evidence})}],
            "response_format":{"type":"json_schema","json_schema":{"name":"policy","strict":True,"schema":schema}},
            "max_completion_tokens":300})
        obj=json.loads(body["choices"][0]["message"]["content"])
        if set(obj)!=set(schema["required"]):raise ValueError("unexpected proposal fields")
        return Policy(**obj)
    def embed(self,texts):
        if not 1<=len(texts)<=51 or any(not isinstance(s,str) or not 1<=len(s)<=1000 for s in texts):
            raise ValueError("embedding bounds")
        body=self._post("embeddings",{"model":self.embedding,"input":texts})
        rows=sorted(body["data"],key=lambda row:row["index"])
        if [r["index"] for r in rows]!=list(range(len(texts))):raise ValueError("embedding index mismatch")
        vectors=[r["embedding"] for r in rows]
        dim=len(vectors[0])
        if not 1<=dim<=4096 or any(len(v)!=dim or any(type(x) not in (float,int) or not math.isfinite(x) for x in v) for v in vectors):
            raise ValueError("invalid embeddings")
        return vectors

def cosine(a,b):
    if len(a)!=len(b):raise ValueError("embedding dimension mismatch")
    den=math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
    return sum(x*y for x,y in zip(a,b))/den if den else 0.

def semantic_retrieve(graph,root,question,model,limit=10):
    if type(limit) is not int or not 1<=limit<=20 or not 1<=len(question)<=1000:
        raise ValueError("retrieval bounds")
    rows=graph.retrieve(root,question,hops=3,limit=50)
    if not rows:return []
    vectors=model.embed([question]+[r["text"] for r in rows])
    out=[dict(r,semantic_score=cosine(vectors[0],v)) for r,v in zip(rows,vectors[1:])]
    return sorted(out,key=lambda r:(-r["semantic_score"],r["id"]))[:limit]
