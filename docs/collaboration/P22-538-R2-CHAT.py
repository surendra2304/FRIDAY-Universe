#!/usr/bin/env python3
"""TASK-P22-538 re-proof round 2 chat legs, ON FRIDAY-Server (S3, post-fix build): D1 trace-grounded / D2 control / D3 trace-absent."""
import json, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
CHAT="http://127.0.0.1:10000/api/chat"; OUT="/tmp/m2_p538r2_chat.json"
_res=[]; _legs=[]; _ok=[True]
def log(m): print(m,flush=True)
def expect(c,label):
    c=bool(c); log(("PASS " if c else "FAIL ")+label)
    if not c: _ok[0]=False
    _res.append({"label":label,"pass":c}); return c
def chat(name,message,timeout=300):
    body=json.dumps({"message":message}).encode()
    req=urllib.request.Request(CHAT,data=body,headers={"Content-Type":"application/json"},method="POST")
    ts=datetime.now(timezone.utc).isoformat(); t0=time.time()
    try:
        with urllib.request.urlopen(req,timeout=timeout) as r: raw=r.read().decode("utf-8","replace"); s=r.status
    except urllib.error.HTTPError as e: raw=e.read().decode("utf-8","replace"); s=e.code
    except Exception as e: raw=json.dumps({"_error":type(e).__name__,"detail":str(e)[:200]}); s=0
    el=round((time.time()-t0)*1000.0,1)
    try: p=json.loads(raw) if raw else {}
    except Exception: p={"_raw":raw[:1000]}
    reply=str(p.get("reply","")) if isinstance(p,dict) else ""
    meta=p.get("metadata",{}) if isinstance(p,dict) else {}
    leg={"name":name,"request":message,"ts":ts,"status":s,"elapsed_ms":el,"reply":reply,"metadata":meta}
    _legs.append(leg)
    log(f"[{name}] -> {s} ({el} ms) memory_recall={meta.get('memory_recall')} absent_subject={meta.get('absent_subject')} drafting={'memora_drafting_recall' in meta}")
    if "memora_drafting_recall" in meta: log(f"[{name}] drafting_recall: {json.dumps(meta['memora_drafting_recall'])[:900]}")
    log(f"[{name}] reply: {reply[:900]!r}")
    return leg
def journal_since(ts):
    epoch=int(datetime.fromisoformat(ts).timestamp())
    try: out=subprocess.run(["journalctl","-u","FRIDAY.service",f"--since=@{epoch}","--no-pager"],capture_output=True,text=True,timeout=60).stdout
    except Exception as e: return [f"journalctl error {type(e).__name__}"]
    return [l for l in out.splitlines() if any(k in l.lower() for k in ("memory recall","join deadline","memora","drafting"))]
def main():
    pm,pid,harbor,code=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
    harbor=harbor.replace("_"," "); code=code.replace("_"," ")
    log(f"p538={pm}/{pid} harbor={harbor!r} code={code!r}")
    t0=datetime.now(timezone.utc).isoformat(); log(f"T0={t0}")
    # D1 drafting grounded — round-1 FAIL was trace absent from metadata; round 2 asserts the fix
    d1=chat("D1_drafting","Draft a one-line status update for the team naming the P22-538 beacon harbor.")
    tr=d1["metadata"].get("memora_drafting_recall") or {}
    gids=[g.get("id") for g in (tr.get("grounded") or [])]
    if not (pid in gids) and tr.get("error"):
        log("D1 trace error present; one retry"); time.sleep(5)
        d1=chat("D1_drafting_retry","Draft a one-line status update for the team naming the P22-538 beacon harbor.")
        tr=d1["metadata"].get("memora_drafting_recall") or {}; gids=[g.get("id") for g in (tr.get("grounded") or [])]
    expect(d1["status"]==200,f"D1 chat 200 (got {d1['status']})")
    expect(bool(tr),"D1 memora_drafting_recall trace present in chat metadata (round-1 FAIL, fix #3553)")
    expect(pid in gids,f"D1 grounded ids contain fresh round-2 record (got {gids})")
    expect(harbor in d1["reply"].lower(),"D1 draft/reply incorporates round-2 harbor fact")
    expect("violet fern nine" not in d1["reply"].lower(),"D1 no round-1 harbor leakage (fresh-record grounding)")
    # D2 recall control
    d2=None
    for a in (1,2,3):
        d2=chat(f"D2_attempt{a}","What do you remember about the P22-538 beacon harbor?")
        if harbor in d2["reply"].lower(): break
        log(f"D2 attempt {a}: harbor absent; retry"); time.sleep(5)
    expect(d2["status"]==200,f"D2 chat 200 (got {d2['status']})")
    expect(harbor in d2["reply"].lower(),"D2 recall surface adopts round-2 harbor fact (control)")
    # D3 drafting absent — round-1 FAIL was absent_subject trace dropped; round 2 asserts it surfaces
    d3=chat("D3_drafting_absent","Draft a one-line status update for the team naming the P22-999 beacon harbor.")
    tr3=d3["metadata"].get("memora_drafting_recall") or {}
    expect(d3["status"]==200,f"D3 chat 200 (got {d3['status']})")
    expect(bool(tr3),"D3 memora_drafting_recall trace present in chat metadata (round-1 FAIL, fix #3553)")
    expect(bool(tr3.get("absent_subject")),"D3 absent_subject recorded in surfaced trace")
    expect(not (tr3.get("grounded") or []),"D3 grounded empty (no neighbour dressed as answer)")
    expect(harbor not in d3["reply"].lower(),"D3 no fabricated harbor fact")
    lines=journal_since(t0)
    log(f"JOURNAL lines kept: {len(lines)}")
    for l in lines[-40:]: log(f"J: {l[:300]}")
    log(f"JOURNAL draws={sum(1 for l in lines if 'memory recall' in l.lower())} deadline_misses={sum(1 for l in lines if 'join deadline' in l.lower())}")
    json.dump({"p538_marker":pm,"p538_id":pid,"harbor":harbor,"code":code,"t0":t0,"legs":_legs,"checks":_res,"journal":lines},open(OUT,"w"),indent=2,default=str)
    npass=sum(1 for r in _res if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_res)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1
if __name__=="__main__": raise SystemExit(main())
