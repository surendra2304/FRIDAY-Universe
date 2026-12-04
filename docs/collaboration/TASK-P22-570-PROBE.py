#!/usr/bin/env python3
"""TASK-P22-570 — VOI-027 calm-window acceptance run 53 probes (read-only + one harness launch).

Run via the FRIDAY Cloud Engineering Bridge `run_shell` tool, server 3
(FRIDAY-Server, hostname friday-server). The launch leg runs the repo
harness /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh
detached (setsid nohup); every other command is read-only. No server
moves, no restarts, no config changes, no deletes.

Sequel of run 52 (TASK-P22-565, M17, CLAIMED — probes run in the next calm
window AFTER run 52 lands). Sequel of run 51 (TASK-P22-550, M17, PR #3563
MERGED 0ac3a9f8, VOI-027 acceptance CONFIRMED, 23rd consecutive pass,
greeting onset 0.53s). Same harness and battery as run 51 unless the
pre-launch diff check shows a voice_acceptance/ change — then file it.

Prep calm check (2026-12-04 12:35:05 IST, first-hand, bridge server 3):
load 0.37/0.34/0.31, uptime 10d 02:55; FRIDAY.service active MainPID 478721
NRestarts 0 (run 51: 475455 — stop+start between runs, flagged); FRIDAY-Voice
active MainPID 415958 NRestarts 0 (unchanged); /health 200, voice :8081/health
200; no participant running; latest run dir 20261203-223522 (run 51 — no
run-52 dir yet); checkout d2674630 (run 51: 01f198dd — moved by the merge
train; harness diff vs run 51 to be checked at launch); RAM 823 MB available
(run 51: 857 MB). Server calm, but probes WAIT for run 52 to land.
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
echo "=== harness diff vs run 51 checkout 01f198dd ==="
git -C /opt/friday_universe/FRIDAY diff 01f198dd..HEAD -- voice_acceptance/ | head -40
free -m | head -2
"""

PRELAUNCH = r"""
echo "=== latest run dirs + status ==="
for d in $(ls -dt /tmp/frd005/runs/*/ | head -3); do echo "-- $d"; ls -la "$d" 2>/dev/null | head -12; cat "$d/status.json" 2>/dev/null; echo; done
echo "=== harness head ==="
head -60 /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh
echo "=== manifest ==="
ls /opt/friday_universe/FRIDAY/voice_acceptance/ | head -30
"""

LAUNCH = r"""
cd /opt/friday_universe/FRIDAY/voice_acceptance && setsid nohup bash run_acceptance.sh > /tmp/frd005/p22570-launch.log 2>&1 < /dev/null & echo "launched bg pid $!"; sleep 8; tail -8 /tmp/frd005/p22570-launch.log
"""

# Run after the call ends (~12 min after launch): RUN_DIR is the newest
# /tmp/frd005/runs/*/ dir created by the launch; room friday-frd005-<stamp>.
POST_RUN = r"""
RUN_DIR=$(ls -dt /tmp/frd005/runs/*/ | head -1)
echo "=== run dir: $RUN_DIR ==="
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
