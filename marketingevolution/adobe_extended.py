"""Fixed-origin read-only Adobe Journey Optimizer and GenStudio integrations."""
import argparse,json,os
from urllib.request import Request,build_opener
from .adobe import NoRedirect

def _read(url,headers):
    req=Request(url,headers={**headers,"Accept":"application/json"},method="GET")
    with build_opener(NoRedirect()).open(req,timeout=15) as r:
        raw=r.read(2_000_001)
        if len(raw)>2_000_000:raise ValueError("Adobe response exceeds bound")
    data=json.loads(raw)
    if not isinstance(data,(dict,list)):raise ValueError("unexpected response")
    return data

def journeys():
    headers={"Authorization":"Bearer "+os.environ["AEP_TOKEN"],"x-api-key":os.environ["AEP_API_KEY"],
             "x-gw-ims-org-id":os.environ["AEP_ORG_ID"],"x-sandbox-name":os.environ["AEP_SANDBOX"]}
    data=_read("https://platform.adobe.io/ajo/journey?pageSize=5",headers)
    if not isinstance(data,dict) or not isinstance(data.get("results"),list):raise ValueError("unexpected journeys envelope")
    return [{k:str(row.get(k,""))[:200] for k in ("id","name","version","type","status")} for row in data["results"][:5] if isinstance(row,dict)]

def experiences():
    # Experimental API. Confirm path/version against Adobe's current OpenAPI before live use.
    headers={"Authorization":"Bearer "+os.environ["GENSTUDIO_TOKEN"],
             "x-api-key":os.environ["GENSTUDIO_API_KEY"],"x-gw-ims-org-id":os.environ["GENSTUDIO_ORG_ID"],
             "X-Adobe-Accept-Experimental":"1"}
    data=_read("https://genstudio.adobe.io/experiences",headers)
    return data  # Approved experience summaries only; no asset redirects followed.

def main():
    p=argparse.ArgumentParser();p.add_argument("resource",choices=("journeys","experiences"));a=p.parse_args()
    print(json.dumps(journeys() if a.resource=="journeys" else experiences(),indent=2))
if __name__=="__main__":main()
