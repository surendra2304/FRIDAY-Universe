#!/usr/bin/env python3
"""TASK-VOI-SPEAKER-ID — checkpoint-1 probe (scoping / before-state).

Run on FRIDAY-Server (server 3) from /tmp/muse3_voi/:
    python3 TASK-VOI-SPEAKER-ID-PROBE.py

Read-only: systemctl status, file reads, greps. No service change, no
restart, no .env edit. Prints one line per expect (PASS/FAIL) plus a
SUMMARY, and exits 0 when the probe itself completed (expects document
the before-state; they flip to PASS as the fix legs land).

Expects:
  E1 service active/running, MainPID recorded
  E2 service entry point is src/friday/voice/livekit_worker.py
  E3 voice-biometrics module present with VoiceProfileManager
  E4 biometrics gate wired into gemini_live_session.py
  E5 gate ENABLED (FRIDAY_VOICE_BIOMETRICS_ENABLED=true)  [before: false]
  E6 owner voiceprint enrolled (data/voice_profile.npy)   [before: absent]
  E7 guest/introduced-person/addressee handling present    [before: none]
  E8 session/conversation layer tracks current speaker     [before: none]
"""

import json
import re
import subprocess
import sys
from pathlib import Path

FRIDAY = Path("/opt/friday_universe/FRIDAY")
VOICE = FRIDAY / "src" / "friday" / "voice"
RESULTS = []


def expect(name, ok, detail):
    RESULTS.append({"expect": name, "pass": bool(ok), "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
    return r.stdout.strip(), r.stderr.strip(), r.returncode


def main():
    # E1 — service state
    out, _, _ = sh("systemctl show FRIDAY-Voice.service "
                   "-p ActiveState,SubState,MainPID,ExecMainStartTimestamp")
    fields = dict(re.findall(r"(\w+)=(.*)", out))
    expect("E1-service-active",
           fields.get("ActiveState") == "active" and fields.get("SubState") == "running",
           f"ActiveState={fields.get('ActiveState')} SubState={fields.get('SubState')} "
           f"MainPID={fields.get('MainPID')} started={fields.get('ExecMainStartTimestamp')}")

    # E2 — entry point
    unit = (Path("/opt/friday_universe/deploy/FRIDAY-Voice.service").read_text()
            if Path("/opt/friday_universe/deploy/FRIDAY-Voice.service").exists() else "")
    expect("E2-entry-livekit-worker",
           "src/friday/voice/livekit_worker.py" in unit,
           "ExecStart runs src/friday/voice/livekit_worker.py"
           if "src/friday/voice/livekit_worker.py" in unit else "entry point not found")

    # E3 — biometrics module present
    mod = FRIDAY / "src" / "friday" / "security" / "voice_biometrics.py"
    src = mod.read_text() if mod.exists() else ""
    expect("E3-biometrics-module",
           all(s in src for s in ("class VoiceProfileManager", "def verify_speaker",
                                  "def is_enrolled", "def enroll_from_frames")),
           f"{mod} present, VoiceProfileManager/verify_speaker/is_enrolled/enroll_from_frames"
           if mod.exists() else "voice_biometrics.py missing")

    # E4 — gate wired into the live session
    sess = (VOICE / "gemini_live_session.py").read_text() \
        if (VOICE / "gemini_live_session.py").exists() else ""
    expect("E4-gate-wired",
           all(s in sess for s in ("_biometrics_gate_active", "_apply_biometrics_gate",
                                   "verify_speaker")),
           "gemini_live_session.py wires _biometrics_gate_active/_apply_biometrics_gate"
           if sess else "gemini_live_session.py missing")

    # E5 — gate enabled via env flag (reads ONLY that one line; no secrets)
    env = FRIDAY / ".env"
    flag = None
    if env.exists():
        for line in env.read_text(errors="replace").splitlines():
            if line.startswith("FRIDAY_VOICE_BIOMETRICS_ENABLED="):
                flag = line.split("=", 1)[1].strip()
    expect("E5-gate-enabled",
           flag == "true",
           f"FRIDAY_VOICE_BIOMETRICS_ENABLED={flag}")

    # E6 — owner voiceprint enrolled
    profile = FRIDAY / "data" / "voice_profile.npy"
    expect("E6-owner-enrolled",
           profile.is_file(),
           f"{profile} exists ({profile.stat().st_size} B)"
           if profile.is_file() else f"{profile} absent")

    # E7 — guest / introduced-person / addressee handling in the voice layer.
    # Match per source LINE; 'reintroduce yourself' in the greeting prompt
    # (gemini_live_session.py:301) is not guest handling and is excluded.
    hits = []
    for py in list(VOICE.glob("*.py")) + list((VOICE / "audio").glob("*.py")):
        for i, line in enumerate(py.read_text(errors="replace").splitlines(), 1):
            low = line.lower()
            if re.search(r"guest|addressee", low):
                hits.append(f"{py.name}:{i}:{line.strip()[:80]}")
            elif re.search(r"introduc", low) and "reintroduce" not in low:
                hits.append(f"{py.name}:{i}:{line.strip()[:80]}")
    expect("E7-guest-handling",
           bool(hits),
           "; ".join(hits) if hits else "no guest/introduced-person/addressee handling in src/friday/voice"
           " (only hit is the greeting prompt 'do not reintroduce yourself')")

    # E8 — session/conversation layer tracks the current speaker
    sess_src = ""
    for name in ("session.py", "conversation.py"):
        p = VOICE / name
        if p.exists():
            sess_src += p.read_text(errors="replace")
    expect("E8-speaker-state",
           bool(re.search(r"current_speaker|active_speaker|speaker_id|addressee", sess_src, re.I)),
           "session/conversation layer tracks current speaker"
           if re.search(r"current_speaker|active_speaker|speaker_id|addressee", sess_src, re.I)
           else "no current-speaker/addressee state in session.py/conversation.py")

    passed = sum(1 for r in RESULTS if r["pass"])
    print(f"SUMMARY: {passed}/{len(RESULTS)} expects PASS")
    print(json.dumps({"expects": RESULTS, "pass": passed, "total": len(RESULTS)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
