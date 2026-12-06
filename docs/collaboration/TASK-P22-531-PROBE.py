#!/usr/bin/env python3
"""Muse 18 TASK-P22-531 — IntelX fast-lane live proof run 3, live leg.
Scope: READ-ONLY bridge run_shell probes on IntelX-Server (server 6) and
FRIDAY-Server (server 3). Standing clearance 7200564540 + settled run_shell
grant (2026-11-26, ruling 7192682851). No writes, no restarts, no env flips,
no credential values read (env var names only). Kill switch untouched.
Follows the run-3 method (M18, TASK-P22-473, PR #3414 MERGED fe4b11a8)."""
import json, subprocess

CLIENT = ["python3", "/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/client.py"]

def call_tool(name, args, tag, timeout=180):
    with open("/tmp/m18_p22531_args.json", "w") as f:
        json.dump(args, f)
    try:
        p = subprocess.run(CLIENT + ["call-tool", "--name", name,
                                     "--arguments-file", "/tmp/m18_p22531_args.json"],
                           capture_output=True, text=True, timeout=timeout)
        print(f"===== {tag} rc={p.returncode} len={len(p.stdout)} =====")
        print(p.stdout[:16000])
        if p.stderr:
            print("STDERR:", p.stderr[:500])
        with open(f"/tmp/m18_p22531_{tag}.json", "w") as f:
            f.write(p.stdout)
        return p.stdout
    except subprocess.TimeoutExpired:
        print(f"===== {tag} TIMEOUT after {timeout}s =====")
        with open(f"/tmp/m18_p22531_{tag}.json", "w") as f:
            f.write("TIMEOUT\n")
        return None

# 0. bridge health / server map
call_tool("get_system_info", {}, "health")

producer = (
    "date -u '+UTC %H:%M:%S'; date '+IST %H:%M:%S %Z'; "
    "echo '=== IntelX.service ==='; systemctl show IntelX.service --property=ActiveState,SubState,MainPID,NRestarts 2>&1; "
    "systemctl status IntelX.service --no-pager 2>&1 | head -8; "
    "echo '=== healthz/health ==='; curl -s -o /dev/null -w 'healthz %{http_code} %{time_total}s\\n' --max-time 10 http://127.0.0.1:8005/healthz; "
    "curl -s --max-time 10 http://127.0.0.1:8005/health | head -c 600; echo; "
    "echo '=== outbox ==='; ls -l /opt/friday_universe/IntelX/data/watches/outbox.jsonl 2>&1; "
    "wc -l /opt/friday_universe/IntelX/data/watches/outbox.jsonl 2>&1; "
    "python3 -c \"import json; rows=[json.loads(l) for l in open('/opt/friday_universe/IntelX/data/watches/outbox.jsonl')]; print('envelopes:', len(rows)); print('classes:', {c: sum(1 for r in rows if r.get('alert_class')==c) for c in set(r.get('alert_class') for r in rows)}); print('scores:', [r.get('score') for r in rows]); print('max score:', max((r.get('score') or 0) for r in rows)); [print(r.get('watch'), r.get('score'), (r.get('title') or '')[:80]) for r in rows]\" 2>&1; "
    "echo '=== instant outbox ==='; find /opt/friday_universe/IntelX/data/watches -name '*instant*' 2>&1; "
    "echo '=== state.json ==='; ls -l /opt/friday_universe/IntelX/data/watches/state.json 2>&1; "
    "echo '=== watch cycles (journal, last 3h) ==='; journalctl -u IntelX.service --since '3 hours ago' --no-pager 2>&1 | grep -i 'alerted' | tail -12"
)
call_tool("run_shell", {"server": 6, "command": producer, "timeout": 150}, "producer", timeout=180)

consumer = (
    "date -u '+UTC %H:%M:%S'; date '+IST %H:%M:%S %Z'; "
    "echo '=== FRIDAY.service ==='; systemctl show FRIDAY.service --property=ActiveState,SubState,MainPID,NRestarts 2>&1; "
    "echo '=== health :10000 ==='; curl -s -o /dev/null -w 'health %{http_code} %{time_total}s\\n' --max-time 10 http://127.0.0.1:10000/health; "
    "echo '=== drainer state ==='; ls -l /opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json 2>&1; "
    "python3 -c \"import json; d=json.load(open('/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json')); print('offset:', d.get('offset'), 'instant_offset:', d.get('instant_offset')); print('delivered_keys:', len(d.get('delivered_keys',[])) if isinstance(d.get('delivered_keys'),list) else d.get('delivered_keys')); print('held:', d.get('held')); print('malformed_total:', d.get('malformed_total')); print('alert_log entries:', len(d.get('alert_log',[]))); [print(e) for e in d.get('alert_log',[])[-3:]]\" 2>&1; "
    "echo '=== consumer outbox copy ==='; ls -l /opt/friday_universe/IntelX/data/watches/outbox.jsonl 2>&1; "
    "echo '=== env names (names only) ==='; tr '\\0' '\\n' < /proc/$(systemctl show FRIDAY.service --property=MainPID --value)/environ 2>/dev/null | grep -i 'intelx\\|WATCH' | cut -d= -f1 | sort"
)
call_tool("run_shell", {"server": 3, "command": consumer, "timeout": 150}, "consumer", timeout=180)
print("DONE")
