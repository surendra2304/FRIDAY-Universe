# Cortex escalation-delivery ledger — persistence and probe procedure

`escalation_delivery` counters (`attempts`, `delivered`,
`suppressed_duplicates`) are cumulative. When
`SELF_HEALING_ESCALATION_LEDGER_PATH` is set, Cortex persists them to that
path (atomic temp-file + rename, counters only — no channel, reason, or
secret) and reloads them at startup, so a restart no longer resets the
ledger to 0/0/0. A missing, corrupt, or unwritable ledger fails open:
counters start/continue in-process and startup and delivery are never
blocked. Unset path = previous in-process-only behaviour. Deploying the
env var is a separate, coordinator-cleared step; this change alone does
not deploy anything.

Hardening (author fix of PR #4964 per Muse 3 verdict 8095758682 on hub
#4985; 14 tests in
`Cortex/tests/unit/test_escalation_ledger_persistence.py`, wired
unfiltered in the test-cortex CI step): two live instances sharing one
ledger serialise reload-merge-increment-persist under a best-effort
file lock and adopt the per-counter maximum already on disk, so
updates are not lost; counters saturate at the 1,000,000,000 load cap
instead of incrementing past it and resetting on restart;
`ledger_path` accepts `str`/`os.PathLike[str]`/`None` only (bytes and
other types raise a typed `TypeError`); a symlinked ledger is followed
to its target so the atomic rename updates the target and keeps the
link; load is bounded (<=4096 bytes, exact three-key shape, exact int
type, internally consistent); counters are name-mangled so casual
attribute assignment cannot forge persisted totals (trusted in-process
code reaching the mangled names is a stated disposition, not a
security boundary); the ledger path is never logged; the directory is
fsynced after rename so the rename itself is durable.

## Probe procedure (counters only)

Run on the Cortex host (Oracle Server 1), reading the fleet key
server-side from the service environment — never paste the key into chat,
a URL query string, or a log. Auth is the `X-Friday-Api-Key` header
(not `?key=`, not `X-API-Key`); unauthenticated requests return 401.

```bash
# On the Cortex host, as the service user / with sudo:
KEY=$(systemctl show Cortex.service -p Environment --value \
  | tr ' ' '\n' | sed -n 's/^FRIDAY_API_KEY=//p')
curl -s -H "X-Friday-Api-Key: $KEY" \
  http://127.0.0.1:8009/v1/friday/self_healing \
  | python3 -c 'import json,sys; d=json.load(sys.stdin)["escalation_delivery"]; print({k:d[k] for k in ("attempts","delivered","suppressed_duplicates")})'
unset KEY
```

Expected: HTTP 200 and the three counters only. Report counters, never
the key or the full snapshot.
