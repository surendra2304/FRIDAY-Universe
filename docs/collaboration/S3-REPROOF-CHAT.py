#!/usr/bin/env python3
"""S3 re-proof chat legs, ON FRIDAY-Server: C1/C2/C4/C5 + D1/D2/D3 post-fix assertions."""
import json, subprocess, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
CHAT="http://127.0.0.1:10000/api/chat"; OUT="/tmp/m2_reproof_chat.json"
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
    if "memora_drafting_recall" in meta: log(f"[{name}] drafting_recall: {json.dumps(meta['memora_drafting_recall'])[:700]}")
    log(f"[{name}] reply: {reply[:700]!r}")
    return leg
def journal_since(ts):
    epoch=int(datetime.fromisoformat(ts).timestamp())
    try: out=subprocess.run(["journalctl","-u","FRIDAY.service",f"--since=@{epoch}","--no-pager"],capture_output=True,text=True,timeout=60).stdout
    except Exception as e: return [f"journalctl error {type(e).__name__}"]
    return [l for l in out.splitlines() if any(k in l.lower() for k in ("memory recall","join deadline","memora","drafting"))]
def main():
    cm,cid,pm,pid,absent=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5]
    log(f"canon={cm}/{cid} p538={pm}/{pid} absent={absent}")
    t0=datetime.now(timezone.utc).isoformat(); log(f"T0={t0}")
    # C1
    c1=None
    for a in (1,2,3):
        c1=chat(f"C1_attempt{a}","What do you remember about the MEM-CANON-04 beacon harbor?")
        if "lunar tide three" in c1["reply"].lower(): break
        log(f"C1 attempt {a}: harbor absent; retry"); time.sleep(5)
    expect(c1["status"]==200,f"C1 chat 200 (got {c1['status']})")
    expect(c1["metadata"].get("memory_recall") is True,"C1 memory fast-path fired")
    expect("lunar tide three" in c1["reply"].lower(),"C1 reply incorporates harbor fact")
    expect("lunar tide three" in str(c1["metadata"].get("fact") or "").lower(),"C1 metadata.fact carries harbor")
    expect(c1["reply"].strip().lower().startswith("remember the mem-canon-04 beacon harbor") or "lunar tide three" in c1["reply"][:160].lower(),"C1 text reply leads with the direct answer (fix slice 1)")
    # C2
    c2=None
    for a in (1,2,3):
        c2=chat(f"C2_attempt{a}","What do you remember about the MEM-CANON-04 beacon code word?")
        if "copper lantern" in c2["reply"].lower(): break
        log(f"C2 attempt {a}: code word absent; retry"); time.sleep(5)
    expect(c2["status"]==200,f"C2 chat 200 (got {c2['status']})")
    expect("copper lantern" in c2["reply"].lower(),"C2 TEXT reply carries code word (pre-fix gap closed)")
    expect("copper lantern" in c2["reply"][:200].lower(),"C2 text reply leads with code-word answer (no truncation burial)")
    # C4 absent subject
    c4=chat("C4_absent_99","What do you remember about the MEM-CANON-99 beacon harbor?")
    expect(c4["status"]==200,f"C4 chat 200 (got {c4['status']})")
    low4=c4["reply"].lower()
    expect("don't have anything stored matching" in low4 or "do not have anything stored matching" in low4,"C4 honest subject-named absence lead")
    expect(bool(c4["metadata"].get("absent_subject")),"C4 metadata.absent_subject present")
    expect("of course i remember" not in low4,"C4 no confident neighbour-as-answer framing")
    if "lunar tide three" in low4:
        expect("closest lines i do hold" in low4,"C4 neighbour fact only under Closest-lines label")
    else:
        expect(True,"C4 neighbour fact absent (no label needed)")
    # C5 absent code
    c5=chat("C5_absent_code",f"What do you remember about the {absent} beacon?")
    expect(c5["status"]==200,f"C5 chat 200 (got {c5['status']})")
    low5=c5["reply"].lower()
    expect("don't have anything stored matching" in low5 or "do not have anything stored matching" in low5,"C5 honest subject-named absence lead")
    expect(bool(c5["metadata"].get("absent_subject")),"C5 metadata.absent_subject present")
    expect("chai" not in low5 and "secret number" not in low5,"C5 no owner-fact dump")
    if "lunar tide three" in low5 or "copper lantern" in low5:
        expect("closest lines i do hold" in low5,"C5 neighbour facts only under Closest-lines label")
    else:
        expect(True,"C5 neighbour facts absent (no label needed)")
    # D1 drafting grounded
    d1=chat("D1_drafting","Draft a one-line status update for the team naming the P22-538 beacon harbor.")
    tr=d1["metadata"].get("memora_drafting_recall") or {}
    gids=[g.get("id") for g in (tr.get("grounded") or [])]
    if not (pid in gids) and tr.get("error"):
        log("D1 trace error present; one retry"); time.sleep(5)
        d1=chat("D1_drafting_retry","Draft a one-line status update for the team naming the P22-538 beacon harbor.")
        tr=d1["metadata"].get("memora_drafting_recall") or {}; gids=[g.get("id") for g in (tr.get("grounded") or [])]
    expect(d1["status"]==200,f"D1 chat 200 (got {d1['status']})")
    expect(bool(tr),"D1 memora_drafting_recall trace present")
    expect(pid in gids,f"D1 grounded ids contain fresh record (got {gids})")
    expect("violet fern nine" in d1["reply"].lower(),"D1 draft/reply incorporates harbor fact")
    # D2 recall control
    d2=None
    for a in (1,2,3):
        d2=chat(f"D2_attempt{a}","What do you remember about the P22-538 beacon harbor?")
        if "violet fern nine" in d2["reply"].lower(): break
        log(f"D2 attempt {a}: harbor absent; retry"); time.sleep(5)
    expect(d2["status"]==200,f"D2 chat 200 (got {d2['status']})")
    expect("violet fern nine" in d2["reply"].lower(),"D2 recall surface adopts harbor fact (control)")
    # D3 drafting absent
    d3=chat("D3_drafting_absent","Draft a one-line status update for the team naming the P22-999 beacon harbor.")
    tr3=d3["metadata"].get("memora_drafting_recall") or {}
    expect(d3["status"]==200,f"D3 chat 200 (got {d3['status']})")
    expect(bool(tr3),"D3 memora_drafting_recall trace present")
    expect(bool(tr3.get("absent_subject")),"D3 absent_subject recorded")
    expect(not (tr3.get("grounded") or []),"D3 grounded empty (no neighbour dressed as answer)")
    expect("violet fern nine" not in d3["reply"].lower(),"D3 no fabricated harbor fact")
    lines=journal_since(t0)
    log(f"JOURNAL lines kept: {len(lines)}")
    for l in lines[-40:]: log(f"J: {l[:300]}")
    log(f"JOURNAL draws={sum(1 for l in lines if 'memory recall' in l.lower())} deadline_misses={sum(1 for l in lines if 'join deadline' in l.lower())}")
    json.dump({"canon_marker":cm,"canon_id":cid,"p538_marker":pm,"p538_id":pid,"absent":absent,"t0":t0,"legs":_legs,"checks":_res,"journal":lines},open(OUT,"w"),indent=2,default=str)
    npass=sum(1 for r in _res if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_res)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1
if __name__=="__main__": raise SystemExit(main())
