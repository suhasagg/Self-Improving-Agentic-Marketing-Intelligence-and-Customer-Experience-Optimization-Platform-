"""Configuration-bound tenant routing: distinct per-tenant databases and tokens."""
from pathlib import Path
import json,os,re
from .api import create_app
from .store import Store
from fastapi import FastAPI

def create_tenant_app():
    # This configuration is trusted deployment input; no caller-selected database paths.
    config=json.loads(os.environ["ME_TENANTS_JSON"])
    root=Path(os.environ.get("ME_TENANT_ROOT","/data/tenants")).resolve()
    if not isinstance(config,dict) or not 1<=len(config)<=20:raise ValueError("tenant count")
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    tokens=set();app=FastAPI(title="MarketingEvolution isolated tenant gateway",docs_url=None,redoc_url=None,openapi_url=None)
    for name,value in config.items():
        if not re.fullmatch(r"[a-z0-9-]{1,32}",name) or not isinstance(value,dict) or set(value)!={"reader","operator"}:
            raise ValueError("invalid tenant configuration")
        r,o=value["reader"],value["operator"]
        if not all(isinstance(t,str) and len(t)>=32 and t.isascii() for t in (r,o)) or r==o or r in tokens or o in tokens:
            raise ValueError("distinct credentials required across tenants")
        tokens.update((r,o))
        path=root/(name+".db")
        if path.is_symlink():raise ValueError("symlink database forbidden")
        app.mount("/tenants/"+name,create_app(Store(path),r,o))
    @app.get("/healthz")
    def health():return {"status":"ok"}
    return app
