#!/bin/sh
# TASK-P22-855 (VOI-027 run 79) — calm-gate probe.
# Run via Friday Bridge run_shell on server 3 (FRIDAY-Server). Read-only.
# Probe 1 ran 2026-12-05 21:24:59 IST, exit 0; gate CLOSED (see TASK-P22-855-EVIDENCE.md).
date '+%Y-%m-%d %H:%M:%S %Z'; uptime
echo '--- FRIDAY ---'
systemctl show FRIDAY.service -p ActiveState,MainPID,NRestarts,MemoryCurrent,MemoryPeak,MemoryMax
echo '--- VOICE ---'
systemctl show FRIDAY-Voice.service -p ActiveState,MainPID,NRestarts,MemoryCurrent,MemoryPeak
echo '--- HEALTH ---'
curl -s -o /dev/null -w '8001:%{http_code} %{time_total}s\n' --max-time 10 http://127.0.0.1:8001/health
curl -s -o /dev/null -w '8081:%{http_code} %{time_total}s\n' --max-time 10 http://127.0.0.1:8081/health
echo '--- HEADROOM 6h ---'
journalctl -u FRIDAY.service --since '6 hours ago' --no-pager 2>/dev/null | grep -ci headroom
journalctl -u FRIDAY.service --since '6 hours ago' --no-pager 2>/dev/null | grep -i headroom | tail -3
