#!/usr/bin/env python3
"""TASK-P22-704 stored-run read-back (Muse TP1, read-only), ON IntelX-Server (S6).

Fetches the two stored live-research runs of run 7 verbatim via IntelX
GET /v1/research/live/{run_id}. The API key is loaded server-side from
IntelX's own EnvironmentFile (/opt/friday_universe/IntelX/.env) in-process;
key VALUES are never printed, logged, or copied off the server
(names/presence only). Prints only run fields + status codes.
"""
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8005"
ENV_PATH = "/opt/friday_universe/IntelX/.env"
RUNS = ["lr_87bc9f6b152b4a9aac3bc1a0", "lr_559fc93cd8504726809ac7f6"]


def load_keys(path):
    found = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            if k.endswith("_API_KEY"):
                found[k] = v.strip().strip('"').strip("'")
    return found


def main():
    keys = load_keys(ENV_PATH)
    print(f"key names present: {sorted(keys.keys())}", flush=True)
    key = keys.get("INTELX_API_KEY") or next(iter(keys.values()), "")
    headers = {"X-API-Key": key, "Authorization": f"Bearer {key}"}
    ok = True
    for run_id in RUNS:
        req = urllib.request.Request(
            BASE + f"/v1/research/live/{run_id}", headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read().decode("utf-8", "replace")
                status = r.status
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            status = e.code
        print(f"[{run_id}] GET -> {status}", flush=True)
        if status != 200:
            print(f"  FAIL body: {raw[:400]}", flush=True)
            ok = False
            continue
        rec = json.loads(raw)
        for k in ("run_id", "task_id", "status", "synthesis_status",
                  "answer_kind", "created_at", "synthesis_error",
                  "source_count", "synthesis_provider", "quotes_verified",
                  "semantic_entailment_verified"):
            if k in rec:
                print(f"  {k}: {rec[k]}", flush=True)
        findings = rec.get("findings") or rec.get("results") or []
        print(f"  findings: {len(findings)}", flush=True)
        for f in findings[:3]:
            if isinstance(f, dict):
                print("   - " + json.dumps(f)[:300], flush=True)
        sources = rec.get("sources") or []
        print(f"  sources: {len(sources)}", flush=True)
        for s in sources[:3]:
            if isinstance(s, dict):
                print("   - " + json.dumps(s)[:300], flush=True)
            else:
                print("   - " + str(s)[:300], flush=True)
    print("SUMMARY " + ("ALL PASS" if ok else "FAILURES PRESENT"), flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
