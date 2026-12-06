#!/usr/bin/env python3
"""Muse 4 TASK-VOI-001 live probe (consolidated) — runs ON FRIDAY-Server
via bridge run_shell (server 3). Read-only, except the documented preflight
(mints a 10-min test JWT; prints no secrets).

Usage: ship base64 via bridge run_shell, e.g.
  python3 muse4_bridge_run.py docs/collaboration/TASK-VOI-001-PROBE.py 3 python3

Checks: host identity, deployed HEAD, FRIDAY + FRIDAY-Voice service state,
/health :10000, deployed-vs-main sha256 of the voice files, the 9-check
voice preflight with env from the LIVE FRIDAY-Voice process (/proc PID
environ — key names only; values never leave the server), token-endpoint
body shape (keys/lengths only), live VOICE session counts, journal error
sampling + attribution by PID.

Evidence from the 2026-12-03 ~22:31-22:38 IST run is filed in
docs/collaboration/TASK-VOI-001-EVIDENCE.md.
"""
import hashlib
import json
import os
import subprocess
import sys

MAIN_SHA = "b6accdf15246d67ec4f292bec7c04e39152cc187"  # rebased from 3bae29f3 at push time; voice files identical between the two mains
EXPECTED = {
    "FRIDAY/scripts/voice_preflight.py":
        "46b7de0b744c203a46aad75290b319e29852c628240a89fbe54b4e8baec17f14",
    "FRIDAY/src/friday/voice/livekit_worker.py":
        "bff0ec9c7cb5b9abd3ada7e684b35e803b942360299bf94eb89be8f06cf9a625",
    "FRIDAY/src/friday/voice/gemini_live_session.py":
        "4faff263074ff35f292ba27032d40e9b27c8cf08fabdad5c72ef06c00eb45cec",
    "docs/voice/VOICE_TEST_KIT_2026-11-10.md":
        "e1c979ef7e9f07867de9f08ff5797f5abb08363d7b518cfb75715f87a4d23c75",
    "FRIDAY/src/friday/voice/accent_phrase_corpus.json":
        "f01bad9afb2f4b153f80be327e27d09844931518c320471d983ca8319e797674",
    "FRIDAY/scripts/accent_scoring_sheet.py":
        "9aa47251c2076e3d12fb70c236a2f29208af60dd392a356926a5cdb1d62eee9d",
}
OUT = {}


def sh(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                           timeout=timeout)
        return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()
    except Exception as e:
        return -1, "", str(e)[:300]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


rc, o, _ = sh("hostname; date -u +%Y-%m-%dT%H:%M:%SZ; uptime")
OUT["host"] = o
print("HOST:", o.replace("\n", " | "))

rc, o, _ = sh("git -C /opt/friday_universe rev-parse HEAD 2>&1; "
              "git -C /opt/friday_universe branch --show-current 2>&1; "
              "git -C /opt/friday_universe status --porcelain 2>&1 | head -25")
OUT["deployed_head"] = o
print("DEPLOYED HEAD + status:\n", o)

for svc in ("FRIDAY.service", "FRIDAY-Voice.service"):
    rc, o, _ = sh(
        f"systemctl show {svc} --property=ActiveState,MainPID,NRestarts,"
        f"ActiveEnterTimestamp,MemoryCurrent 2>&1")
    OUT[svc] = o
    print(svc, ":", o.replace("\n", " | "))

rc, o, _ = sh("curl -s -m 10 -w ' HTTP:%{http_code} %{time_total}s' "
              "http://127.0.0.1:10000/health 2>&1 | head -c 600")
OUT["health_10000"] = o
print("HEALTH :10000:", o[:400])

OUT["files"] = {}
for rel, exp in EXPECTED.items():
    p = "/opt/friday_universe/" + rel
    try:
        got = sha256(p)
        match = got == exp
    except Exception as exc:
        got, match = f"ERR {exc}", False
    OUT["files"][rel] = {"match": match, "sha": got[:12]}
    print(f"FILE {rel}: match={match} sha={got[:12]}")

# Live process env: KEY NAMES ONLY (never values).
rc, o, _ = sh("tr '\\0' '\\n' < /proc/415958/environ 2>&1 | cut -d= -f1 | sort | "
              "grep -iE 'LIVEKIT|GEMINI|GOOGLE' ")
OUT["voice_env_names"] = o
print("VOICE process env names:\n", o)

# Preflight with the LIVE process env (values stay on the server).
env = dict(os.environ)
try:
    with open("/proc/415958/environ", "rb") as f:
        for item in f.read().split(b"\0"):
            if b"=" in item:
                k, v = item.split(b"=", 1)
                env[k.decode(errors="replace")] = v.decode(errors="replace")
except Exception as exc:
    OUT["live_env_error"] = str(exc)[:200]
venv_py = "/opt/friday_universe/venv/bin/python"
preflight = "/opt/friday_universe/FRIDAY/scripts/voice_preflight.py"
try:
    r = subprocess.run([venv_py, preflight], capture_output=True, text=True,
                       timeout=90, env=env, cwd="/opt/friday_universe/FRIDAY")
    OUT["preflight_rc"] = r.returncode
    OUT["preflight_out"] = r.stdout[-3000:]
    print("PREFLIGHT (live env) rc:", r.returncode)
    print(r.stdout[-3000:])
except Exception as exc:
    OUT["preflight_error"] = str(exc)[:300]
    print("PREFLIGHT error:", str(exc)[:300])

# Token endpoint body shape — keys + lengths only, NO values.
try:
    import urllib.request
    req = urllib.request.Request(
        "http://127.0.0.1:10000/api/livekit/token?room=preflight-room&identity=preflight-probe",
        headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = resp.read()
        OUT["token_status"] = resp.status
        OUT["token_len"] = len(body)
        j = json.loads(body)
        OUT["token_keys"] = list(j.keys()) if isinstance(j, dict) else "non-dict"
        tok = j.get("token") if isinstance(j, dict) else None
        OUT["token_field"] = ("present, %d chars, %d dot-segments"
                              % (len(tok), tok.count(".") + 1)) if isinstance(tok, str) else "absent"
        print("TOKEN endpoint:", OUT["token_status"], "len", OUT["token_len"],
              "keys", OUT.get("token_keys"), "token:", OUT.get("token_field"))
except Exception as exc:
    OUT["token_error"] = str(exc)[:300]
    print("TOKEN endpoint error:", str(exc)[:300])

rc, o, _ = sh("journalctl -u FRIDAY-Voice --since '2026-12-03 00:00 UTC' --no-pager 2>&1 "
              "| grep -c 'VOICE session closed'")
OUT["sessions_closed_today"] = o
print("VOICE sessions closed today:", o)
rc, o, _ = sh("journalctl -u FRIDAY-Voice --since '-60 min' --no-pager 2>&1 "
              "| grep -ciE 'error|traceback|exception'")
OUT["errors_last_60m"] = o
print("ERROR lines last 60 min:", o)
rc, o, _ = sh("journalctl -u FRIDAY-Voice --since '2026-12-02' --no-pager 2>&1 "
              "| grep -iE 'error|traceback|exception' | grep -oE 'python\\[[0-9]+\\]' "
              "| sort | uniq -c | sort -rn | head -5")
OUT["error_pids"] = o
print("PIDs in error lines since Dec 2:\n", o)

# Voice suites on the server venv.
try:
    r = subprocess.run(
        [venv_py, "-m", "pytest", "tests/test_livekit_token.py",
         "tests/test_gemini_live_voice.py", "-q", "-p", "no:cacheprovider"],
        capture_output=True, text=True, timeout=150,
        cwd="/opt/friday_universe/FRIDAY")
    OUT["suites_rc"] = r.returncode
    OUT["suites_out"] = (r.stdout or "")[-500:]
    print("SUITES rc:", r.returncode)
    print((r.stdout or "")[-500:])
except subprocess.TimeoutExpired:
    OUT["suites_rc"] = "TIMEOUT"
    print("SUITES: TIMEOUT after 150s")
except Exception as exc:
    OUT["suites_error"] = str(exc)[:300]
    print("SUITES error:", str(exc)[:300])

with open("/tmp/muse4voi001_probe.json", "w") as f:
    json.dump(OUT, f, indent=1)
print("WROTE /tmp/muse4voi001_probe.json")
