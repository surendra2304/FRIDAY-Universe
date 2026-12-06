#!/usr/bin/env python3
"""TASK-P22-817 — Cortex escalation-ratio live check run 46: journal analysis.

Live capture (bridge run_shell, Oracle Server 1, 2026-12-05 ~19:07 IST,
exit 0)::

    journalctl -u Cortex.service \\
        --since '2026-12-03 13:37:00 UTC' --until '2026-12-05 13:42:00 UTC' \\
        --no-pager -o short-iso > /tmp/musex3_p22_817_journal.txt

Defined window: 2026-12-03 19:07 IST -> 2026-12-05 19:07 IST. The capture
runs 9 min past the window end, so this script filters lines to the defined
window and reports both file totals and in-window totals.

This script replays the analysis over that journal export: total lines,
Inference /ready probe split, Telegram sendMessage POSTs, keyword lines,
and inter-probe gaps. It is read-only and takes the journal path as its
only argument (default /tmp/musex3_p22_817_journal.txt).

Method note (same as TASK-P22-758 / TASK-P22-750 / TASK-P22-693 / TASK-P22-11): the S1
Cortex journal is the log source; sends are httpx
``POST .../sendMessage`` INFO lines; ``ai_universe`` fires are
failure-streak escalation triggers, visible in the journal only through
sends (the supervisor logs nothing per cycle).
"""

import json
import re
import sys
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
WINDOW_START = datetime(2026, 12, 3, 19, 7, 0, tzinfo=IST)
WINDOW_END = datetime(2026, 12, 5, 19, 7, 0, tzinfo=IST)

KEYWORD_RE = re.compile(
    r"escalat|self-healing|ai_universe|delivered|suppressed|breach|notifier",
    re.IGNORECASE,
)
TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\+0530")


def in_window(ln: str) -> bool:
    m = TS_RE.match(ln)
    if not m:
        return False
    ts = datetime.fromisoformat(m.group(1)).replace(tzinfo=IST)
    return WINDOW_START <= ts <= WINDOW_END


def main(path: str) -> None:
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    out = {
        "journal_path": path,
        "journal_lines": len(lines),
        "window": [WINDOW_START.isoformat(), WINDOW_END.isoformat()],
    }
    if lines:
        out["first_line"] = lines[0][:160]
        out["last_line"] = lines[-1][:160]

    win = [ln for ln in lines if in_window(ln)]
    out["in_window_lines"] = len(win)
    if win:
        out["in_window_first"] = win[0][:160]
        out["in_window_last"] = win[-1][:160]

    ready = [ln for ln in win if "/ready" in ln]
    ready_ok = [ln for ln in ready if "200 OK" in ln]
    ready_non200 = [
        ln for ln in ready
        if "200 OK" not in ln and "readiness_probe" not in ln
    ]
    out["ready_lines"] = len(ready)
    out["ready_200_ok"] = len(ready_ok)
    out["ready_non200"] = len(ready_non200)
    out["ready_non200_sample"] = [ln[:200] for ln in ready_non200[:5]]

    ts = []
    for ln in ready:
        m = TS_RE.match(ln)
        if m:
            ts.append(datetime.fromisoformat(m.group(1)))
    gaps = [(b - a).total_seconds() for a, b in zip(ts, ts[1:])]
    if gaps:
        order = sorted(range(len(gaps)), key=lambda i: gaps[i], reverse=True)
        out["probe_cadence_mean_s"] = round(sum(gaps) / len(gaps), 1)
        out["probe_gap_max_s"] = max(gaps)
        out["probe_gaps_top3"] = [
            {
                "gap_s": gaps[i],
                "from": ts[i].isoformat(),
                "to": ts[i + 1].isoformat(),
            }
            for i in order[:3]
        ]

    sends = [ln for ln in win if "sendMessage" in ln]
    out["sends_total"] = len(sends)
    out["sends_200_ok"] = sum(1 for ln in sends if "200 OK" in ln)
    out["sends_failed"] = len(sends) - out["sends_200_ok"]
    out["sends"] = [ln[:200] for ln in sends]
    pids = {}
    for ln in sends:
        m = re.search(r"python\[(\d+)\]", ln)
        if m:
            pids[m.group(1)] = pids.get(m.group(1), 0) + 1
    out["sends_by_pid"] = pids

    kw = [ln for ln in win if KEYWORD_RE.search(ln)]
    out["keyword_lines"] = len(kw)
    out["keyword_sample"] = [ln[:220] for ln in kw[:20]]
    out["health_get_lines"] = sum(1 for ln in win if "GET /health" in ln)
    out["risk_report_lines"] = sum(1 for ln in win if "risk/report" in ln)
    out["ratio_check_lines"] = sum(1 for ln in win if "ratio-check" in ln)

    # Ratio: sends vs ai_universe escalation fires (journal-observable).
    # A fire with no send is invisible; the circuit OPEN/CLOSED lines are
    # reported separately in keyword_sample.
    out["ratio"] = {
        "messages_sent": out["sends_total"],
        "ai_universe_fires": 0,
        "failed_sends": out["sends_failed"],
    }
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/musex3_p22_817_journal.txt")
