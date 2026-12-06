#!/usr/bin/env python3
"""S3 re-proof mint leg, ON S1: two fresh UNIVERSAL records (MEM-CANON-04 + P22-538)."""
import json, random, string, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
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
def call(agent,method,path,keys,body=None,auth=True):
    h={"Content-Type":"application/json","X-Access-Purpose":"S3 re-proof MEM-CANON-04 + TASK-P22-538"}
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
    s,w,_=call("sentinel","POST","/v1/memories",keys,{"agent_id":"sentinel","content_text":content,"scope":"PRIVATE","memory_type":"episodic","idempotency_key":f"reproof-{marker}","source":task,"task_id":task,"provenance":{"test_data":True,"task":task,"reproof":True}})
    expect(s in (200,201),f"{task} write PRIVATE 2xx (got {s})")
    mid=w.get("id") if isinstance(w,dict) else None
    if not mid: print("FAIL no id",json.dumps(w)[:300]); return None
    print(f"{task} MEMORY_ID={mid}",flush=True)
    s,p,_=call("sentinel","POST","/v1/promotion/promote",keys,{"memory_id":mid,"target_scope":"SHARED","shared_with":["friday"],"reason":f"{task} S3 re-proof promote"})
    expect(s==200 and p.get("scope")=="SHARED",f"{task} promote SHARED (got {s})")
    s,p,_=call("sentinel","POST","/v1/promotion/promote",keys,{"memory_id":mid,"target_scope":"UNIVERSAL","reason":f"{task} S3 re-proof promote"})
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
    r1="".join(random.choices(string.ascii_lowercase+string.digits,k=6))
    r2="".join(random.choices(string.ascii_lowercase+string.digits,k=6))
    cm=f"MEMCAN04R-{stamp}-{r1}"; pm=f"P22538R-{stamp}-{r2}"
    absent=f"MEMCAN04R-ABSENT-{r1}zz"
    s,h,_=call("memora","GET","/health",keys,auth=False)
    expect(s==200,f"health 200 (got {s})")
    cc=(f"MEM-CANON-04 verification beacon note [{cm}]. "
        "Remember the MEM-CANON-04 beacon harbor: lunar tide three. "
        "Remember the MEM-CANON-04 beacon code word: copper lantern. "
        "This synthetic universal memory exists only for the MEM-CANON-04 S3 re-proof; safe to ignore.")
    pc=(f"P22-538 verification beacon note [{pm}]. "
        "Remember the P22-538 beacon harbor: violet fern nine. "
        "Remember the P22-538 beacon code word: marigold ledger. "
        "This synthetic universal memory exists only for the TASK-P22-538 S3 re-proof; safe to ignore.")
    cid=mint(keys,"TASK-MEM-CANON-04",cm,cc,"mem-canon-04 beacon harbor")
    pid=mint(keys,"TASK-P22-538",pm,pc,"p22-538 beacon harbor")
    print(f"MINTED canon_marker={cm} canon_id={cid} p538_marker={pm} p538_id={pid} absent={absent}",flush=True)
    json.dump({"canon_marker":cm,"canon_id":cid,"p538_marker":pm,"p538_id":pid,"absent":absent,"checks":_res},open("/tmp/m2_reproof_mint.json","w"),indent=2)
    npass=sum(1 for r in _res if r["pass"])
    print(f"SUMMARY checks {npass}/{len(_res)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}",flush=True)
    return 0 if (_ok[0] and cid and pid) else 1
if __name__=="__main__": raise SystemExit(main())
