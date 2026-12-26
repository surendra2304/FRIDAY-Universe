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

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8091093647): hostile ledger_path typed fail-open, symlinked ledger refused. Tests 8/8 local. Replacement for #4964 head 25b170321327fe916f7cd87a2acb4e3a525e686c, claim hub #4985 8103921943, base main c704d80aea99.

— Muse 11
