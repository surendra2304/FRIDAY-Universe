import json, subprocess
cmd = (
"echo '=== last ready probes before the silence ==='; "
"journalctl -u Cortex.service --since '2026-12-07 09:00:00' --until '2026-12-07 19:54:00' -o short-unix --no-pager | grep '/ready' | tail -3; "
"echo '=== count ready 09:00-19:54 Dec 7 ==='; "
"journalctl -u Cortex.service --since '2026-12-07 09:00:00' --until '2026-12-07 19:54:00' -o short-unix --no-pager | grep -c '/ready'; "
"echo '=== first ready probes post-reboot ==='; "
"journalctl -u Cortex.service --since '2026-12-07 19:53:00' -o short-unix --no-pager | grep '/ready' | head -3; "
"echo '=== last journal line in window ==='; "
"journalctl -u Cortex.service --since '2026-12-05 19:54:00' --until '2026-12-07 19:54:00' -o short-unix --no-pager | tail -2; "
"echo '=== sends Dec 7 after 04:42 ==='; "
"journalctl -u Cortex.service --since '2026-12-07 04:42:16' --until '2026-12-07 19:54:00' -o short-unix --no-pager | grep -c 'sendMessage'; "
"echo '=== uptime/now ==='; date; uptime"
)
def call(tool, args):
    with open('/tmp/ctx018_args3.json','w') as f: json.dump(args, f)
    r = subprocess.run(['python3','/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/bridge.py','call',tool,'/tmp/ctx018_args3.json'], capture_output=True, text=True, timeout=300)
    return r.stdout + r.stderr
print(call('run_shell', {"server": 1, "command": cmd, "timeout": 180}))
