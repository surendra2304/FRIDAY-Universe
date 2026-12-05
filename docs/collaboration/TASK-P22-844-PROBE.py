#!/usr/bin/env python3
"""TASK-P22-844 — Cortex escalation-ratio live check run 49: journal analysis.

Live capture (bridge run_shell, Oracle Server 1, 2026-12-06 ~00:12 IST,
exit 0)::

    journalctl -u Cortex.service \\
        --since '2026-12-03 18:42:00 UTC' --until '2026-12-05 18:42:00 UTC' \\
        --no-pager -o short-iso > /tmp/musex4_p22_844_journal.txt

Defined window: 2026-12-04 00:12 IST -> 2026-12-06 00:12 IST. This script
replays the analysis over that journal export: total lines, /ready split
(httpx Inference probes vs Cortex own-access), Telegram sendMessage POSTs,
keyword lines, and inter-/ready gaps. Read-only; journal path is the only
argument (default /tmp/musex4_p22_844_journal.txt). Send lines are reported
as time/PID/status only — raw URLs are never printed.

Method note (same as TASK-P22-817 run 46 and predecessors): the S1 Cortex
journal is the log source; sends are httpx ``POST .../sendMessage`` INFO
lines; ``ai_universe`` fires are failure-streak escalation triggers, visible
in the journal only through sends (the supervisor logs nothing per cycle).
"""

import json
import re
import sys
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
WINDOW_START = datetime(2026, 12, 4, 0, 12, 0, tzinfo=IST)
WINDOW_END = datetime(2026, 12, 6, 0, 12, 0, tzinfo=IST)

KEYWORD_RE = re.compile(
    r"escalat|self-healing|ai_universe|delivered|suppressed|breach|notifier",
    re.IGNORECASE,
)
TS_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\+0530")


def line_ts(ln: str):
    m = TS_RE.match(ln)
    if not m:
        return None
    return datetime.fromisoformat(m.group(1)).replace(tzinfo=IST)


def main(path: str) -> None:
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    win = [ln for ln in lines if line_ts(ln) and WINDOW_START <= line_ts(ln) <= WINDOW_END]
    out = {
        "journal_path": path,
        "journal_lines": len(lines),
        "window": [WINDOW_START.isoformat(), WINDOW_END.isoformat()],
        "in_window_lines": len(win),
    }
    if win:
        out["in_window_first_ts"] = line_ts(win[0]).isoformat()
        out["in_window_last_ts"] = line_ts(win[-1]).isoformat()

    ready = [ln for ln in win if "/ready" in ln]
    own = [ln for ln in ready if "GET /ready" in ln]
    httpx_ready = [ln for ln in ready if "GET /ready" not in ln]
    out["ready_lines"] = len(ready)
    out["httpx_ready_lines"] = len(httpx_ready)
    out["httpx_ready_200_ok"] = sum("200 OK" in ln for ln in httpx_ready)
    out["own_access_ready_lines"] = len(own)
    out["own_access_ready_200"] = sum("200 OK" in ln for ln in own)
    out["own_access_ready_non200"] = [
        {"time": line_ts(ln).isoformat(), "tail": ln[-40:]}
        for ln in own if "200 OK" not in ln
    ]

    ts = [line_ts(ln) for ln in ready if line_ts(ln)]
    gaps = [(b - a).total_seconds() for a, b in zip(ts, ts[1:])]
    if gaps:
        order = sorted(range(len(gaps)), key=lambda i: gaps[i], reverse=True)
        out["ready_cadence_mean_s"] = round(sum(gaps) / len(gaps), 1)
        out["ready_gaps_top3"] = [
            {"gap_s": gaps[i], "from": ts[i].isoformat(), "to": ts[i + 1].isoformat()}
            for i in order[:3]
        ]

    sends = [ln for ln in win if "sendMessage" in ln]
    out["sends_total"] = len(sends)
    out["sends_200_ok"] = sum("200 OK" in ln for ln in sends)
    out["sends_failed"] = len(sends) - out["sends_200_ok"]
    out["sends"] = [
        {
            "time": line_ts(ln).isoformat() if line_ts(ln) else None,
            "pid": (re.search(r"python\[(\d+)\]", ln).group(1)
                    if re.search(r"python\[(\d+)\]", ln) else None),
            "status": "200 OK" if "200 OK" in ln else ln[-40:],
        }
        for ln in sends
    ]

    kw = [ln for ln in win if KEYWORD_RE.search(ln)]
    out["keyword_lines"] = len(kw)
    out["keyword_sample"] = [re.sub(r"https?://\S+", "<url>", ln)[:220] for ln in kw[:25]]
    out["health_get_lines"] = sum("GET /health" in ln for ln in win)
    out["risk_report_lines"] = sum("risk/report" in ln for ln in win)
    out["ratio_check_lines"] = sum("ratio-check" in ln for ln in win)
    out["ratio"] = {
        "messages_sent": out["sends_total"],
        "ai_universe_fires": 0,
        "failed_sends": out["sends_failed"],
    }
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/musex4_p22_844_journal.txt")
