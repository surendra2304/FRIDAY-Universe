#!/usr/bin/env python3
"""S3 re-proof cleanup, ON S1: hard-delete both records + verify gone."""
import json, sys, time, urllib.error, urllib.request
BASE="http://127.0.0.1:8002"; ENV_PATH="/opt/friday_universe/Memora/.env"
KV={"sentinel":"SENTINEL_API_KEY","friday":"FRIDAY_API_KEY","futuris":"FUTURIS_API_KEY","memora":"MEMORA_API_KEY"}
_res=[]; _ok=[True]
def expect(c,label):
    c=bool(c); print(("PASS " if c else "FAIL ")+label,flush=True)
    if not c: _ok[0]=False
    _res.append({"label":label,"pass":c}); return c
def load_keys(p):
    f={}
    for line in open(p):
        line=line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        k,v=line.split("=",1); k=k.strip()
        if k in KV.values(): f[k]=v.strip().strip('"').strip("'")
    return f
def call(agent,method,path,keys,body=None):
    h={"Content-Type":"application/json","X-Access-Purpose":"S3 re-proof cleanup MEM-CANON-04 + TASK-P22-538","X-Agent-Name":agent,"X-API-Key":keys[KV[agent]]}
    data=json.dumps(body).encode() if body is not None else None
    req=urllib.request.Request(BASE+path,data=data,headers=h,method=method)
    t0=time.time()
    try:
        with urllib.request.urlopen(req,timeout=120) as r: raw=r.read().decode("utf-8","replace"); s=r.status
    except urllib.error.HTTPError as e: raw=e.read().decode("utf-8","replace"); s=e.code
    except Exception as e: raw=json.dumps({"_error":type(e).__name__}); s=0
    el=round((time.time()-t0)*1000.0,1)
    try: p=json.loads(raw) if raw else {}
    except Exception: p={"_raw":raw[:300]}
    print(f"[{agent}] {method} {path} -> {s} ({el} ms)",flush=True)
    return s,p
def carries(p,marker):
    mems=p.get("memories") or [] if isinstance(p,dict) else []
    return [m.get("id") for m in mems if isinstance(m,dict) and marker in json.dumps(m)]
def clean(keys,task,mid,marker,query):
    s,d=call("sentinel","DELETE",f"/v1/memories/{mid}?hard=true",keys)
    expect(s==403,f"{task} owner hard-delete UNIVERSAL 403 by design (got {s})")
    s,d=call("memora","DELETE",f"/v1/memories/{mid}?hard=true",keys)
    expect(s==200 and d.get("status")=="hard_deleted",f"{task} service hard delete 200 (got {s} {json.dumps(d)[:160]})")
    for a in ("sentinel","friday","futuris"):
        s,r=call(a,"GET",f"/v1/memories/{mid}",keys)
        expect(s==404,f"{task} GET-after-delete {a} 404 (got {s})")
    s,b=call("friday","POST","/v1/context",keys,{"task_query":query,"agent_id":"friday","purpose":"S3 re-proof post-cleanup search","token_budget":4000,"max_candidates":30})
    c=carries(b,marker) if s==200 else ["?"]
    expect(s==200 and len(c)==0,f"{task} post-cleanup marker search 0 carrying (status {s}, carrying {len(c)})")
    s,a=call("memora","GET",f"/audit?memory_id={mid}&limit=100",keys)
    rows=a if isinstance(a,list) else (a.get("rows") or a.get("items") or [])
    hd=[x for x in rows if isinstance(x,dict) and x.get("action")=="MEMORY_HARD_DELETED"]
    print(f"{task} AUDIT status={s} rows={len(rows)} hard_deleted_rows={len(hd)}",flush=True)
def main():
    cm,cid,pm,pid=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
    keys=load_keys(ENV_PATH)
    clean(keys,"TASK-MEM-CANON-04",cid,cm,f"MEM-CANON-04 beacon harbor {cm}")
    clean(keys,"TASK-P22-538",pid,pm,f"P22-538 beacon harbor {pm}")
    json.dump({"checks":_res},open("/tmp/m2_reproof_cleanup.json","w"),indent=2)
    npass=sum(1 for r in _res if r["pass"])
    print(f"SUMMARY checks {npass}/{len(_res)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}",flush=True)
    return 0 if _ok[0] else 1
if __name__=="__main__": raise SystemExit(main())
