#!/usr/bin/env python3
"""TASK-P22-11 re-proof probe 1 (Muse TP1, 2026-12-07).
Read-only live reads on Oracle Server 1 (Cortex host).
Method mirrors the original P22-11 run (evidence doc TASK-P22-11-EVIDENCE.md,
same as TASK-P9-04): S1 Cortex journal is the log source; sends are httpx
`POST .../sendMessage` INFO lines; `ai_universe` fires are failure-streak
escalation triggers, journal-invisible except through sends.

Window: 2026-12-05 11:45 IST -> run time (~2026-12-07 11:45 IST), 48h.
Original window was 2026-11-29 12:43 -> 2026-12-01 12:43 IST, covered
36h47m44s (journal gap 11h12m); 5,897 journal lines; 3,710 Inference /ready
probes all 200 OK; 6 Telegram sendMessage POSTs all HTTP 200 OK; 0
ai_universe fires; residual ~1 send / 6.7h vs pre-#1054-fix 247 / 48h.

Run on S1 via bridge run_shell: python3 /tmp/p2211_probe1.py
Writes receipt JSON to /tmp/p2211_receipt1.json on S1; prints compact summary.
"""
import json, re, subprocess, sys
from datetime import datetime, timezone

IST = timezone.utc  # placeholder; journalctl uses server local time (IST)
WIN_START = "2026-12-05 11:45:00"

def jc(*args):
    cmd = ["journalctl", "-u", "Cortex.service", "--no-pager"] + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return r.stdout

def count(pat, lines):
    rx = re.compile(pat)
    return sum(1 for ln in lines if rx.search(ln))

def main():
    now = subprocess.run(["date", "+%Y-%m-%d %H:%M:%S %Z"],
                         capture_output=True, text=True).stdout.strip()
    raw = jc("--since", WIN_START)
    lines = raw.splitlines()
    R = {"probe": "TASK-P22-11-REPROOF-PROBE1", "window_start_ist": WIN_START,
         "run_time_server": now, "journal_lines_window": len(lines)}
    if lines:
        R["first_line"] = lines[0][:200]
        R["last_line"] = lines[-1][:200]
    # sends: httpx POST .../sendMessage INFO lines
    sends = [ln for ln in lines if "sendMessage" in ln and "POST" in ln]
    R["sendmessage_post_lines"] = len(sends)
    R["sends"] = [ln[:220] for ln in sends]
    ok = sum(1 for ln in sends if "200 OK" in ln or " 200 " in ln or '"200"' in ln)
    R["sends_http_200"] = ok
    R["sends_non_200"] = [ln[:220] for ln in sends
                          if not ("200 OK" in ln or " 200 " in ln or '"200"' in ln)]
    R["ai_universe_lines"] = count(r"ai_universe", lines)
    R["escalation_keyword_lines"] = count(
        r"escalat|self-healing|delivered|suppressed|breach|notifier", lines)
    R["fallback_warning_lines"] = count(r"deterministic fallback", lines)
    R["ready_probes"] = count(r"GET http://10\.0\.0\.121:8001/ready", lines)
    R["ready_200"] = count(r"GET http://10\.0\.0\.121:8001/ready.*200 OK", lines)
    R["health_lines"] = count(r"GET /health", lines)
    R["self_healing_endpoint"] = count(r"GET /v1/friday/self_healing", lines)
    R["risk_report_lines"] = count(r"/api/v1/cortex/risk/report", lines)
    R["risk_report_errors"] = count(
        r"/api/v1/cortex/risk/report.*( 500 | 403 | 401 )", lines)
    R["ratio_check_alerts"] = count(r"self-healing ratio-check", lines)
    # inter-probe gaps from /ready timestamps (first token is the journal timestamp)
    ts = []
    for ln in lines:
        if "/ready" in ln:
            m = re.match(r"^(\w{3} \d{2} \d{2}:\d{2}:\d{2})", ln)
            if m:
                ts.append(m.group(1))
    R["ready_probe_timestamps_sample"] = ts[:3] + ts[-3:] if ts else []
    with open("/tmp/p2211_receipt1.json", "w") as f:
        json.dump(R, f, indent=2)
    print(json.dumps(R, indent=2))

if __name__ == "__main__":
    main()
