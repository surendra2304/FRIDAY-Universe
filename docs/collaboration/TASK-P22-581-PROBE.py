#!/usr/bin/env python3
"""TASK-P22-581 — Inference dispatch-hop question (P22-559 follow-up).

Run via the FRIDAY Cloud Engineering Bridge `run_shell` tool, server 3
(FRIDAY-Server, hostname friday-server). Legs 1-5 are read-only; leg 6
sends ONE /api/chat turn (explicit delegation to Inference) and reads the
dispatch report before/after. No server moves, no restarts, no config
changes, no deletes. Raw reply saved to /tmp/m17_p22581_reqD.json on
FRIDAY-Server.

Run: 2026-12-04 ~11:03-11:07 IST. Result: first live Inference dispatch
record observed (total 2 -> 3, inference 1, task_22acbae6d3a7 COMPLETED,
execution via groq/openai/gpt-oss-20b); dispatch_ms 10640.2 of total
13887.2 (76.6%). See docs/collaboration/TASK-P22-581-EVIDENCE.md.
"""
import json, subprocess

def bc(tool, args, cap=120):
    p = subprocess.run(["python3", "bridge_call.py", tool, json.dumps(args), str(cap)],
                       capture_output=True, text=True, timeout=cap + 90)
    return p.stdout

LEG1 = r'''
date -u; date; hostname; uptime
echo "=== services ==="
systemctl is-active FRIDAY.service Inference.service FRIDAY-Voice.service
systemctl show FRIDAY.service -p MainPID -p NRestarts -p ActiveState
systemctl show Inference.service -p MainPID -p NRestarts -p ActiveState
echo "=== health ==="
curl -s -o /dev/null -w "friday :10000/health %{http_code} %{time_total}s\n" --max-time 10 http://127.0.0.1:10000/health
curl -s -o /dev/null -w "inference :8001/ %{http_code} %{time_total}s\n" --max-time 10 http://127.0.0.1:8001/
echo "=== listening ==="
ss -ltnp 2>/dev/null | grep -E ":10000|:8001|:8081" || netstat -ltnp 2>/dev/null | grep -E ":10000|:8001|:8081"
echo "=== checkout ==="
git -C /opt/friday_universe rev-parse HEAD 2>/dev/null; git -C /opt/friday_universe status --porcelain 2>/dev/null | head -5
git -C /opt/friday_universe/FRIDAY rev-parse HEAD 2>/dev/null
echo "=== dispatch report ==="
curl -s --max-time 15 http://127.0.0.1:10000/api/v1/dispatch/records/report | head -c 3000; echo
echo "=== routing decision code ==="
grep -rn "DIRECT_REASONING" /opt/friday_universe/FRIDAY --include="*.py" -l 2>/dev/null | head
grep -rn "DIRECT_REASONING" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | head -20
'''

LEG2 = r'''
echo "=== CapabilityRouter source (non-test) ==="
grep -rn "class CapabilityRouter" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | grep -v tests
echo "=== ExecutionCapabilityType definition ==="
grep -rn "class ExecutionCapabilityType" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | grep -v tests
echo "=== route_request definition ==="
grep -rn "def route_request" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | grep -v tests
echo "=== Inference dispatch record creation ==="
grep -rn "inference" /opt/friday_universe/FRIDAY --include="*.py" -i 2>/dev/null | grep -v tests | grep -iE "dispatch|agent_name|\"inference\"|'inference'|8001" | head -30
echo "=== :8001 callers ==="
grep -rn "8001" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | grep -v tests | head -20
echo "=== dispatch records store: file or memory? ==="
grep -rn "dispatch/records\|dispatch_records\|records/report" /opt/friday_universe/FRIDAY --include="*.py" 2>/dev/null | grep -v tests | head -20
'''

LEG3 = r'''
R=/opt/friday_universe/FRIDAY/src/friday/routing/capability_router.py
B=/opt/friday_universe/FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py
echo "=== capability enum (lines 34-113) ==="; sed -n '34,113p' "$R"
echo "=== route_request (lines 424-560) ==="; sed -n '424,560p' "$R"
echo "=== dispatch bus targets + store (lines 140-260) ==="; sed -n '140,260p' "$B"
echo "=== dispatch record creation ==="; grep -n "def \|records\[|records\.append\|_records\|store\|json.dump\|json.load\|open(" "$B" | head -40
'''

LEG4 = r'''
echo "=== dispatch_ms (non-test) ==="
grep -rn "dispatch_ms" /opt/friday_universe/FRIDAY/src /opt/friday_universe/FRIDAY/apps --include="*.py" 2>/dev/null | grep -v tests | head -20
echo "=== bus.dispatch Inference callers (non-test) ==="
grep -rn "dispatch[^_a-z]*(\s*[\"']Inference[\"']\|dispatch_async[^_a-z]*(\s*[\"']Inference[\"']\|\"Inference\", \|'Inference', " /opt/friday_universe/FRIDAY/src /opt/friday_universe/FRIDAY/apps --include="*.py" 2>/dev/null | grep -v tests | head -20
echo "=== response_synthesizer INFERENCE_URL use ==="
sed -n '25,120p' /opt/friday_universe/FRIDAY/src/friday/api/response_synthesizer.py
echo "=== TaskRecordStore backing ==="
grep -rn "class TaskRecordStore\|def get_shared_task_records" /opt/friday_universe/FRIDAY/apps/core/src/friday_core/task_records.py 2>/dev/null
sed -n '1,80p' /opt/friday_universe/FRIDAY/apps/core/src/friday_core/task_records.py 2>/dev/null | head -80
'''

LEG5 = r'''
echo "=== server.py dispatch_ms context (lines 3330-3400) ==="
sed -n '3330,3400p' /opt/friday_universe/FRIDAY/src/friday/api/server.py
echo "=== fleet_dispatch.py ==="
wc -l /opt/friday_universe/FRIDAY/src/friday/tools/builtin/fleet_dispatch.py
cat /opt/friday_universe/FRIDAY/src/friday/tools/builtin/fleet_dispatch.py
'''

LEG6 = r'''
echo "=== dispatch report BEFORE ==="
curl -s --max-time 15 http://127.0.0.1:10000/api/v1/dispatch/records/report; echo
echo "=== request D: explicit Inference delegation ==="
date -u
curl -s --max-time 180 -w "\nHTTP %{http_code} total %{time_total}s\n" -X POST http://127.0.0.1:10000/api/chat -H "Content-Type: application/json" -d '{"message": "Assign a quick task to Inference: what is 17 times 23, and show the reasoning steps."}' -o /tmp/m17_p22581_reqD.json
echo "=== reply metadata ==="
python3 -c "
import json
d = json.load(open('/tmp/m17_p22581_reqD.json'))
print('keys:', sorted(d.keys()))
m = d.get('metadata') or {}
for k in ('routed_capability','target_agent','fast_path','success','duration_seconds','delegation_dispatch','receipt','task_state','probe_success'):
    if k in m: print(k, '=', json.dumps(m[k], default=str))
print('latency_ms =', m.get('latency_ms'))
print('reply[:400] =', str(d.get('reply',''))[:400])
"
echo "=== dispatch report AFTER ==="
curl -s --max-time 15 http://127.0.0.1:10000/api/v1/dispatch/records/report; echo
date -u
'''

if __name__ == "__main__":
    import sys
    legs = {"1": LEG1, "2": LEG2, "3": LEG3, "4": LEG4, "5": LEG5, "6": LEG6}
    for n in sys.argv[1:] or ["1", "2", "3", "4", "5", "6"]:
        cap = 240 if n == "6" else 120
        print(f"##### LEG {n} #####")
        print(bc("run_shell", {"server": 3, "command": legs[n]}, cap=cap))
