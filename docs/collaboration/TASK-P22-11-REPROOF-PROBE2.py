#!/usr/bin/env python3
"""TASK-P22-11 re-proof probe 2 (Muse TP1, 2026-12-07).
Read-only live reads on Oracle Server 1 (Cortex host).
Attribution pass: for each Telegram send found by probe 1, pull the journal
+-10 min around it (mirrors the original P22-11 attribution check); verify
the #1054 fix is still present in the live code; record service state.
Run on S1 via bridge run_shell: python3 /tmp/p2211_probe2.py
Writes receipt JSON to /tmp/p2211_receipt2.json on S1; prints compact summary.
"""
import json, re, subprocess
from datetime import datetime, timedelta

def run(cmd, timeout=120):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.stdout.strip()

def main():
    R = {"probe": "TASK-P22-11-REPROOF-PROBE2"}
    try:
        r1 = json.load(open("/tmp/p2211_receipt1.json"))
    except Exception as e:
        print(json.dumps({"error": "receipt1 missing: %s" % e}))
        return
    R["sends_seen_by_probe1"] = r1.get("sendmessage_post_lines")
    # parse send timestamps: journal lines look like "Dec 07 10:22:09 host ..."
    windows = []
    for ln in r1.get("sends", []):
        m = re.match(r"^(\w{3} \d{2} \d{2}:\d{2}:\d{2})", ln)
        if not m:
            continue
        t = datetime.strptime("2026 " + m.group(1), "%Y %b %d %H:%M:%S")
        lo = (t - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
        hi = (t + timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")
        out = run(["journalctl", "-u", "Cortex.service", "--no-pager",
                   "--since", lo, "--until", hi])
        wlines = out.splitlines()
        windows.append({"send": ln[:200], "window": "%s .. %s" % (lo, hi),
                        "lines": len(wlines),
                        "non_send_lines": [x[:200] for x in wlines
                                           if "sendMessage" not in x][:10]})
    R["send_windows"] = windows
    # #1054 fix still in live code?
    grep = run(["grep", "-rn", "dedupe_window_seconds",
                "/opt/friday_universe/Cortex/packages/core/src/cortex_core/resilience.py"])
    R["dedupe_grep"] = grep[:300] if grep else "NOT FOUND"
    grep2 = run(["grep", "-rn", "class EscalationNotifier",
                 "/opt/friday_universe/Cortex/packages/core/src/cortex_core/"])
    R["notifier_grep"] = grep2[:300] if grep2 else "NOT FOUND"
    # only production sendMessage call site (excluding tests)
    grep3 = run(["grep", "-rn", "sendMessage",
                 "/opt/friday_universe/Cortex", "--include=*.py"])
    sites = [ln for ln in grep3.splitlines() if "/test" not in ln and "test_" not in ln]
    R["sendmessage_call_sites_non_test"] = [ln[:200] for ln in sites][:10]
    R["sendmessage_call_sites_non_test_count"] = len(sites)
    # service state
    R["service_active"] = run(["systemctl", "is-active", "Cortex.service"])
    R["service_show"] = run(["systemctl", "show", "Cortex.service",
                             "-p", "MainPID,NRestarts,MemoryCurrent"])
    R["health"] = run(["curl", "-s", "-m", "10", "-w", " HTTP:%{http_code}",
                       "http://127.0.0.1:8009/health"])[:300]
    with open("/tmp/p2211_receipt2.json", "w") as f:
        json.dump(R, f, indent=2)
    print(json.dumps(R, indent=2))

if __name__ == "__main__":
    main()
