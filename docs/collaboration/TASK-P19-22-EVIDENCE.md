# TASK-P19-22 — Memora 401 Invalid-agent-credentials defect (F2 repair leg)

- Claim: hub #2451 comment 7291514043 (WATCH399 assignment 7291303086).
  Branch `muse7/task-p19-22` from main `74b275cd`.
- Five states: implemented YES / tested YES (unit, below) / merged NO /
  deployed NO / production-verified NO.

## Diagnosis (first-hand, main 74b275cd)

- Live symptom (prior traces, quoted): P17-03 run 4 hops 2-3 and P19-21
  cp1 hop 2 failed with HTTP 401 `Invalid agent credentials` at the
  Memora gate; hop 3 then refused 503 (circuit open).
- Memora side (`Memora/apps/api/dependencies.py`): the expected key is
  resolved by `X-Agent-Name` via `AGENT_API_KEY_ENV_VARS`
  (`friday -> FRIDAY_API_KEY`, L15-27); a supplied key that does not
  match the named agent's key raises 401 `Invalid agent credentials`
  (L355-356). `MEMORA_API_KEY` authenticates the `memora` identity
  alone (L347-351).
- Bus side (`FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`,
  pre-fix): the Memora credential fell back through
  `FRIDAY_DISPATCH_MEMORA_API_KEY -> FRIDAY_MEMORA_API_KEY ->
  MEMORA_API_KEY`, i.e. to Memora's own identity key, and
  `X-Agent-Name` was sent only when the optional
  `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` env var was set. A friday
  caller presenting the memora identity key (or no agent name) is
  exactly the live 401.

## Fix

- Memora dispatch resolves the CALLER key only:
  `FRIDAY_DISPATCH_MEMORA_API_KEY` or `FRIDAY_API_KEY`; never
  `MEMORA_API_KEY`. With neither set the bus sends no key (fail
  closed) instead of a wrong-identity key.
- Memora dispatch sends `X-Agent-Name: FRIDAY` by default; the
  `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` env override still wins.
- `AgentDispatchConfig.extra_headers` is now a declared field carried
  through `register_agent`; other agents' resolution is unchanged.

## Tests

- New `FRIDAY/tests/test_dispatch_bus_memora_auth.py` (5 tests):
  friday identity + caller key headers; no fallback to the memora
  identity key; dispatch-specific key wins; env extra-header
  override; Inference resolution unchanged.
- Patched code: 5 passed. Pre-fix code: the Memora tests fail
  (regression signature), Inference test passes.

## Live leg (owed, not claimed)

- From this VM the Memora health route (`http://10.0.0.121:8002/health`)
  is unreachable (curl http=000); no live proof is claimed here.
- Apply leg after merge: deploy to FRIDAY (S1), confirm the FRIDAY
  env carries `FRIDAY_API_KEY` equal to Memora's (hash-compare MATCH
  only; no key value read or printed), restart FRIDAY, then re-probe
  the hop chain (P19-21 / P17-03 run 5) for 4/4. No credential was
  inspected or changed in this leg; no server move, no merge.
