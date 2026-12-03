#!/usr/bin/env python3
"""TASK-P22-550 — VOI-027 calm-window acceptance run 51 probes (read-only + one harness launch).

Run via the FRIDAY Cloud Engineering Bridge `run_shell` tool, server 3
(FRIDAY-Server, hostname friday-server). The launch leg runs the repo
harness /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh
detached (setsid nohup); every other command is read-only. No server
moves, no restarts, no config changes, no deletes.

Sequel of run 50 (TASK-P22-547, M3, PR #3543 OPEN, PASS).
Same harness checkout and battery — git diff 2c69befd..01f198dd -- voice_acceptance/ EMPTY,
verified first-hand 04:04 IST; utterances fingerprint aa5a36eb5f5a reused.
"""

CALM_CHECK = r"""
date -u; hostname; uptime
echo "=== services ==="
systemctl is-active FRIDAY.service FRIDAY-Voice.service
systemctl show FRIDAY.service -p MainPID -p NRestarts -p ActiveState
systemctl show FRIDAY-Voice.service -p MainPID -p NRestarts -p ActiveState
echo "=== health ==="
curl -s -o /dev/null -w "friday :8001/health %{http_code}\n" --max-time 10 http://127.0.0.1:8001/health
curl -s -o /dev/null -w "voice :8081/health %{http_code}\n" --max-time 10 http://127.0.0.1:8081/health
echo "=== harness ==="
ls /tmp/frd005/ 2>/dev/null | head -20
ls -dt /tmp/frd005/runs/*/ 2>/dev/null | head -5
find /opt/friday_universe -maxdepth 3 -name "run_acceptance.sh" 2>/dev/null
echo "=== participants / harness procs ==="
ps aux | grep -E "run_acceptance|frd005" | grep -v grep | head -10
echo "=== checkout ==="
git -C /opt/friday_universe/FRIDAY rev-parse HEAD 2>/dev/null || echo "FRIDAY checkout not at that path"
free -m | head -2
"""

PRELAUNCH = r"""
echo "=== latest run dirs + status ==="
for d in /tmp/frd005/runs/20261203-212127 /tmp/frd005/runs/20261203-185333 /tmp/frd005/runs/20261203-155330; do echo "-- $d"; ls -la "$d" 2>/dev/null | head -12; cat "$d/status.json" 2>/dev/null; echo; done
echo "=== harness head ==="
head -60 /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh
echo "=== manifest ==="
ls /opt/friday_universe/FRIDAY/voice_acceptance/ | head -30
"""

LAUNCH = r"""
cd /opt/friday_universe/FRIDAY/voice_acceptance && setsid nohup bash run_acceptance.sh > /tmp/frd005/p22550-launch.log 2>&1 < /dev/null & echo "launched bg pid $!"; sleep 8; tail -8 /tmp/frd005/p22550-launch.log
"""

# Run after the call ends (~12 min after launch): RUN_DIR is
# /tmp/frd005/runs/20261203-223522, room friday-frd005-20261203-223522.
POST_RUN = r"""
RUN_DIR=/tmp/frd005/runs/20261203-223522
echo "=== run dir ==="
ls -la "$RUN_DIR"
echo "=== status ==="
cat "$RUN_DIR/status.json"
echo "=== results.md ==="
cat "$RUN_DIR/results.md"
echo "=== results.json ==="
cat "$RUN_DIR/results.json"
echo "=== sha256 ==="
sha256sum "$RUN_DIR/journal.txt" "$RUN_DIR/results.json" "$RUN_DIR/results.md" "$RUN_DIR/"*_timeline.json "$RUN_DIR/status.json" "$RUN_DIR/utterances_manifest.json"
echo "=== post-run health ==="
systemctl is-active FRIDAY.service FRIDAY-Voice.service
systemctl show FRIDAY.service -p MainPID -p NRestarts
systemctl show FRIDAY-Voice.service -p MainPID -p NRestarts
curl -s -o /dev/null -w "friday :8001/health %{http_code}\n" --max-time 10 http://127.0.0.1:8001/health
curl -s -o /dev/null -w "voice :8081/health %{http_code}\n" --max-time 10 http://127.0.0.1:8081/health
ps aux | grep -E "run_acceptance|frd005" | grep -v grep | head -5
echo "=== journal greps ==="
grep -n "full capacity" "$RUN_DIR/journal.txt" | head -10
grep -n "plugin_send_audio_events\|plugin_sent_audio_events\|plugin_shed_silence_events" "$RUN_DIR/journal.txt" | tail -5
"""

if __name__ == "__main__":
    print(CALM_CHECK)
    print(PRELAUNCH)
    print(LAUNCH)
    print(POST_RUN)
