#!/usr/bin/env python3
"""TASK-P22-538 re-proof round 2 mint leg, ON S1: one fresh UNIVERSAL record (fresh harbor/code word, no round-1 collision)."""
import json, random, string, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
BASE="http://127.0.0.1:8002"; ENV_PATH="/opt/friday_universe/Memora/.env"
KV={"sentinel":"SENTINEL_API_KEY","friday":"FRIDAY_API_KEY","futuris":"FUTURIS_API_KEY","memora":"MEMORA_API_KEY"}
HARBOR="amber willow six"; CODE="saffron compass"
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
def call(agent,method,path,keys,body=None,auth=True):
    h={"Content-Type":"application/json","X-Access-Purpose":"TASK-P22-538 re-proof round 2"}
    if auth: h["X-Agent-Name"]=agent; h["X-API-Key"]=keys[KV[agent]]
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
    return s,p,el
def mint(keys, task, marker, content, subject_query):
    s,w,_=call("sentinel","POST","/v1/memories",keys,{"agent_id":"sentinel","content_text":content,"scope":"PRIVATE","memory_type":"episodic","idempotency_key":f"reproof2-{marker}","source":task,"task_id":task,"provenance":{"test_data":True,"task":task,"reproof":True,"round":2}})
    expect(s in (200,201),f"{task} write PRIVATE 2xx (got {s})")
    mid=w.get("id") if isinstance(w,dict) else None
    if not mid: print("FAIL no id",json.dumps(w)[:300]); return None
    print(f"{task} MEMORY_ID={mid}",flush=True)
    s,p,_=call("sentinel","POST","/v1/promotion/promote",keys,{"memory_id":mid,"target_scope":"SHARED","shared_with":["friday"],"reason":f"{task} re-proof round 2 promote"})
    expect(s==200 and p.get("scope")=="SHARED",f"{task} promote SHARED (got {s})")
    s,p,_=call("sentinel","POST","/v1/promotion/promote",keys,{"memory_id":mid,"target_scope":"UNIVERSAL","reason":f"{task} re-proof round 2 promote"})
    expect(s==200 and p.get("scope")=="UNIVERSAL",f"{task} promote UNIVERSAL (got {s})")
    s,r,_=call("futuris","GET",f"/v1/memories/{mid}",keys)
    expect(s==200 and r.get("scope")=="UNIVERSAL" and marker in str(r.get("content_text","")),f"{task} futuris GET 200 UNIVERSAL + marker (got {s})")
    q=urllib.parse.quote(subject_query)
    s,sr,_=call("friday","GET",f"/v1/memories/search?q={q}&limit=10&min_score=0",keys)
    hits=sr.get("hits") or sr.get("results") or sr.get("memories") or [] if isinstance(sr,dict) else []
    rank=None
    for i,h in enumerate(hits):
        if isinstance(h,dict) and h.get("id")==mid: rank=i+1; break
    print(f"{task} subject search rank={rank} hits={len(hits)}",flush=True)
    expect(s==200 and rank==1,f"{task} subject search rank 1 (status {s}, rank {rank})")
    return mid
def main():
    keys=load_keys(ENV_PATH)
    print("key names present:",sorted(keys.keys()),flush=True)
    now=datetime.now(timezone.utc); stamp=now.strftime("%Y%m%d-%H%M")
    r="".join(random.choices(string.ascii_lowercase+string.digits,k=6))
    pm=f"P22538R2-{stamp}-{r}"
    s,h,_=call("memora","GET","/health",keys,auth=False)
    expect(s==200,f"health 200 (got {s})")
    pc=(f"P22-538 round-2 verification beacon note [{pm}]. "
        f"Remember the P22-538 beacon harbor: {HARBOR}. "
        f"Remember the P22-538 beacon code word: {CODE}. "
        "This synthetic universal memory exists only for the TASK-P22-538 re-proof round 2; safe to ignore.")
    pid=mint(keys,"TASK-P22-538",pm,pc,"p22-538 beacon harbor")
    print(f"MINTED p538_marker={pm} p538_id={pid} harbor={HARBOR} code={CODE}",flush=True)
    json.dump({"p538_marker":pm,"p538_id":pid,"harbor":HARBOR,"code":CODE,"checks":_res},open("/tmp/m2_p538r2_mint.json","w"),indent=2)
    npass=sum(1 for r in _res if r["pass"])
    print(f"SUMMARY checks {npass}/{len(_res)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}",flush=True)
    return 0 if (_ok[0] and pid) else 1
if __name__=="__main__": raise SystemExit(main())
