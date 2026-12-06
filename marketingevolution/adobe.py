"""Read-only AEP catalog adapter. Live credentials required."""
import os,json
from urllib.request import Request,build_opener,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def datasets():
    env={k:os.environ[k] for k in ("AEP_TOKEN","AEP_API_KEY","AEP_ORG_ID","AEP_SANDBOX")}
    req=Request("https://platform.adobe.io/data/foundation/catalog/dataSets?limit=10",
        headers={"Authorization":"Bearer "+env["AEP_TOKEN"],"x-api-key":env["AEP_API_KEY"],
                 "x-gw-ims-org-id":env["AEP_ORG_ID"],"x-sandbox-name":env["AEP_SANDBOX"],
                 "Accept":"application/json"})
    with build_opener(NoRedirect()).open(req,timeout=15) as r:
        raw=r.read(1000001)
        if len(raw)>1000000: raise ValueError("response exceeds cap")
    body=json.loads(raw)
    if not isinstance(body,dict): raise ValueError("unexpected catalog response")
    return [{"id":str(k),"name":str(v.get("name",""))[:200]} for k,v in list(body.items())[:10] if isinstance(v,dict)]
