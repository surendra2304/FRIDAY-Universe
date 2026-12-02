"""TASK-P22-180 probe: prove POST /v1/task/execute live on S1 Forge (:8006).

Re-runs the live leg from the evidence doc via the bridge run_shell tool.
Read-only on the fleet except for two side-effect-free `ping` executions
(delegate_task returns ONLINE for ping; no build, no file write, no state
change). The API key is NEVER printed, stored, or embedded here: it is read
from the service's own env file into a remote-shell variable on Server 1
and unset immediately after use. Only key-name presence counts are printed.

Usage: python3 TASK-P22-180-PROBE.py   (from the repo root)
Requires: ~/workspace/custom-connectors/custom.friday-bridge/bin/client.py
"""
import json
import subprocess
import sys

CLIENT = "/home/hatch/workspace/custom-connectors/custom.friday-bridge/bin/client.py"
BRIDGE = "/opt/friday_universe/Forge/.env"  # on Server 1, mode 600


def run_shell(server, command):
    args = {"server": server, "command": command, "timeout": 120}
    with open("/tmp/p22180_args.json", "w") as f:
        json.dump(args, f)
    out = subprocess.run(
        ["python3", CLIENT, "call-tool", "--name", "run_shell",
         "--arguments-file", "/tmp/p22180_args.json"],
        capture_output=True, text=True, timeout=180,
    )
    payload = json.loads(out.stdout[out.stdout.index("{"):])
    result = payload["structuredContent"]["result"]
    # The bridge appends a trailing "[exit code N]" marker; drop it so
    # exact-match checks (status codes, True/False) parse cleanly.
    lines = result.rstrip().splitlines()
    if lines and lines[-1].strip().startswith("[exit code"):
        result = "\n".join(lines[:-1])
    return result


def main():
    checks = []

    # 1. Service liveness.
    r = run_shell(1, "systemctl show Forge.service -p ActiveState,MainPID,NRestarts"
                      " 2>&1; curl -s -o /dev/null -w 'health %{http_code} %{time_total}s\\n'"
                      " --max-time 30 http://127.0.0.1:8006/health")
    print("== service =="); print(r)
    checks.append(("service active + /health 200", "ActiveState=active" in r and "health 200" in r))

    # 2. Unauthenticated POST must be 401 (route exists, gated — not 404).
    r = run_shell(1, "curl -s -o /dev/null -w '%{http_code}' --max-time 30 -X POST"
                      " http://127.0.0.1:8006/v1/task/execute -H 'Content-Type: application/json'"
                      " -d '{\"task_id\":\"p22180-probe-unauth\",\"source_agent\":\"friday\","
                      "\"target_agent\":\"forge\",\"action\":\"ping\",\"payload\":{}}'")
    print("== unauthenticated POST status ==", r.strip())
    checks.append(("unauthenticated POST is 401", r.strip() == "401"))

    # 3. Route registered in the live OpenAPI.
    r = run_shell(1, "curl -s --max-time 30 http://127.0.0.1:8006/openapi.json | python3 -c"
                      " \"import json,sys; print('/v1/task/execute' in json.load(sys.stdin).get('paths',{}))\"")
    print("== openapi lists /v1/task/execute ==", r.strip())
    checks.append(("openapi lists route", r.strip() == "True"))

    # 4+5. Authenticated pings: canonical envelope, then dispatch-bus wire shape.
    # Key stays in a remote-shell variable; never printed or returned.
    for tag, task_id, body in [
        ("canonical", "p22180-live-probe-1",
         '{"task_id":"p22180-live-probe-1","source_agent":"friday","target_agent":"forge","action":"ping","payload":{}}'),
        ("fleet-wire", "p22180-live-probe-fleet",
         '{"task_id":"p22180-live-probe-fleet","agent":"forge","action":"ping","payload":{},'
         '"priority":"100","timeout_sec":30.0,"source_agent":"FRIDAY"}'),
    ]:
        cmd = (
            "set +x; KEY=$(grep '^FORGE_API_KEY=' " + BRIDGE + " | cut -d= -f2-); "
            "curl -s --max-time 60 -X POST http://127.0.0.1:8006/v1/task/execute "
            "-H 'Content-Type: application/json' -H \"X-API-Key: $KEY\" -d '" + body + "'; "
            "unset KEY"
        )
        r = run_shell(1, cmd)
        print(f"== authenticated ping ({tag}) =="); print(r)
        try:
            d = json.loads(r)
            ok = (d["task_id"] == task_id and d["status"] == "SUCCESS"
                  and d["result"]["engine_status"] == "ONLINE")
        except Exception:
            ok = False
        checks.append((f"authenticated ping {tag} SUCCESS+ONLINE", ok))

    # 6. Journal receipts on the live service.
    r = run_shell(1, "journalctl -u Forge.service --since '10 minutes ago' --no-pager 2>&1"
                     " | grep -c 'FORGE_DELEGATE.*Received action .ping.'")
    count = int(r.strip().splitlines()[0].strip() or 0)
    print("== journal ping receipts (last 10 min) ==", count)
    checks.append(("journal shows ping receipts", count >= 2))

    print("\n== CHECKS ==")
    failed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        failed += 0 if ok else 1
    print(f"{len(checks) - failed}/{len(checks)} PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
