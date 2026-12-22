#!/usr/bin/env python3
"""Read-only FRIDAY canonical metadata capture and offline preimage gate."""
import argparse
import hashlib
import json
import re
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path("/opt/friday_universe")
PACKAGE = "FRIDAY/src/friday/"
HTML = "FRIDAY/ui/out/index.html"
SOURCE_FILES = tuple(PACKAGE + path for path in (
    "api/server.py",
    "proactive/daily_update.py",
    "agent/mixins/cognitive.py",
    "agent/read_only_snapshots.py",
    "agent/specialist_result_reads.py",
    "api/browser_vision.py",
    "api/chat_budget.py",
    "autonomous/owner_capabilities.py",
    "autonomous/repair_loop.py",
    "cognition/source_cards.py",
    "memory/memora_client.py",
))
ADDED_FILES = frozenset(PACKAGE + p for p in (
    "agent/read_only_snapshots.py", "agent/specialist_result_reads.py",
    "api/browser_vision.py", "api/chat_budget.py", "autonomous/owner_capabilities.py",
))
PROPERTIES = ("WorkingDirectory","ActiveState","MainPID","BindPaths","BindReadOnlyPaths","RootDirectory","RootImage")
class Blocked(ValueError):
    pass

def require(condition, reason):
    if not condition: raise Blocked(reason)

def cmd(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True,timeout=8).stdout.strip()

def digest_path(root, relative, git_blob):
    candidate = root
    for part in relative.split("/"):
        candidate = candidate / part
        if candidate.is_symlink():
            raise Blocked("symlink in allowlisted path: " + relative)
    if not candidate.exists():
        return None
    require(candidate.is_file(), "not a regular allowlisted file: " + relative)
    require(candidate.stat().st_size <= 20*1024*1024, "unexpected source size")
    data = candidate.read_bytes()
    if git_blob:
        return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    return hashlib.sha256(data).hexdigest()

def capture():
    host=socket.gethostname().split(".")[0]
    require(host=="friday-server", "capture restricted to expected Server 3")
    require(ROOT.resolve()==ROOT and ROOT.is_dir(), "unexpected canonical root")
    unit = dict(line.split("=",1) for line in cmd("systemctl","show","FRIDAY.service",*[f"--property={x}" for x in PROPERTIES]).splitlines())
    return {
        "host":host,
        "checkout_head":cmd("git","--no-optional-locks","-C",str(ROOT),"rev-parse","HEAD"),
        "dirty_count":len(cmd("git","--no-optional-locks","-C",str(ROOT),"status","--porcelain").splitlines()),
        "unit":unit,
        "voice_active":cmd("systemctl","is-active","FRIDAY-Voice.service"),
        "source_blobs":{p:digest_path(ROOT,p,True) for p in SOURCE_FILES},
        "html_sha256":digest_path(ROOT,HTML,False),
    }

def validate(snapshot, expected):
    require(set(expected)=={"checkout_head","dirty_count","source_blobs","html_sha256"}, "invalid expected manifest structure")
    require(snapshot.get("host")=="friday-server", "wrong host")
    expected_sources=expected["source_blobs"]
    actual_sources=snapshot.get("source_blobs") or {}
    require(set(expected_sources)==set(SOURCE_FILES)==set(actual_sources), "unexpected or missing source path; allowlist only")
    require(re.fullmatch("[0-9a-f]{40}",expected["checkout_head"]), "invalid expected checkout head")
    require(snapshot.get("checkout_head")==expected["checkout_head"],"checkout head changed")
    require(type(expected["dirty_count"]) is int and expected["dirty_count"]>=0 and snapshot.get("dirty_count")==expected["dirty_count"],"checkout dirty count changed")
    for path in SOURCE_FILES:
        value=expected_sources[path]
        require((value is None and path in ADDED_FILES) or (path not in ADDED_FILES and isinstance(value,str) and re.fullmatch("[0-9a-f]{40}",value)), "invalid expected source blob: "+path)
        require(actual_sources[path]==value,"source preimage mismatch: "+path)
    require(re.fullmatch("[0-9a-f]{64}",expected["html_sha256"]), "invalid expected HTML digest")
    require(snapshot.get("html_sha256")==expected["html_sha256"],"HTML preimage mismatch")
    unit=snapshot.get("unit") or {}
    require(set(unit)==set(PROPERTIES),"unknown or missing unit property")
    require(unit.get("WorkingDirectory")==str(ROOT/"FRIDAY"), "unexpected working directory")
    require(unit.get("ActiveState")=="active" and snapshot.get("voice_active")=="active", "FRIDAY or voice not active")
    require(re.fullmatch("[1-9][0-9]*",str(unit.get("MainPID",""))), "invalid FRIDAY PID")
    require(all(unit.get(p)=="" for p in ("BindPaths","BindReadOnlyPaths","RootDirectory","RootImage")), "unexpected active namespace/mount settings")
    return {"mode":"dry-run-only","canonical_preimages":"verified","checkout_head":expected["checkout_head"],"html_sha256":expected["html_sha256"],"source_blobs":expected_sources}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture",action="store_true")
    p.add_argument("--snapshot",type=Path)
    p.add_argument("--expected",type=Path)
    args=p.parse_args()
    try:
        if args.capture and not args.snapshot and not args.expected:
            result=capture()
        elif not args.capture and args.snapshot and args.expected:
            result=validate(json.loads(args.snapshot.read_text()),json.loads(args.expected.read_text()))
        else: raise Blocked("choose --capture OR --snapshot FILE --expected FILE")
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as e:
        print("CANONICAL PREFLIGHT REFUSED: "+str(e),file=sys.stderr)
        return 2
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0

if __name__=="__main__":sys.exit(main())
