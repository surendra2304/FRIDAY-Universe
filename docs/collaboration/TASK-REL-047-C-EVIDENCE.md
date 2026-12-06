# TASK-REL-047-C — Evidence: REL-045 TUNE 4 re-proven (IntelX AIUniverseProvider 60 s timeout)

- **Worker:** Muse TP10
- **Claim:** hub #3204 comment 7377441311 (2026-12-03 ~17:29 IST); board #64 AVAILABLE / owner null / P1; branch `musetp10/task-rel-047-c`
- **Acceptance (Batch 1a v3 spec):** when IntelX's LLM client is instantiated by the live service on IntelX-Server, the resulting AIUniverseProvider must carry `timeout_seconds = 60.0`, and a call to a controlled endpoint responding after 50 seconds must complete without a timeout exception.
- **Live leg executed:** 2026-12-03 18:25–18:27 IST (12:55:46Z–12:57:27Z) on IntelX-Server (fleet server 6, host `ip-172-26-4-138`) via Friday Bridge `run_shell`, cwd `/opt/friday_universe/IntelX`, interpreter `/opt/friday_universe/venv/bin/python` (the same interpreter the `IntelX.service` unit runs). Probe: `TASK-REL-047-C-PROBE.py` (this PR). Results file on server: `/tmp/rel047c_results.json`, sha256 `5220f8b99bb4bd7d833d7cc52588485d642804044d6ae4bafbf8de5c5b36b289`; probe sha256 `95a1b18260697f942debae6f28953624b0819fd0ad8e999cff3d287cd9fd9fa7`.

## Results (all three legs PASS)

| Leg | What ran | Result |
| --- | --- | --- |
| 1 — live construction | `get_settings()` (deployed `.env`) → `ModelGateway(settings)` → `_get_provider()` (the live service's own construction path, `intelx/models/gateway.py:48`) | provider `inference`, class `AIUniverseProvider`, **`timeout_seconds = 60.0`** |
| 2 — 50 s controlled response | `AIUniverseProvider(base_url=<local stub>, settings=<live settings>)` → `complete()` against a stub that sleeps 50 s before answering `POST /v1/intelx/research` | **completed in 50.12 s**, no timeout exception; response `REL-047-C controlled delayed response`, sha256 `18a43158df14fc2fc9891480d7bcc4fccbe753a46490341d3ad98c7ade94a495` |
| 3 — negative control | same stub, `timeout_seconds=5.0` provider | **failed in 5.04 s** with `ProviderError: AI-Universe connection error` — proves leg 2's survival is attributable to the 60 s timeout, not to a fast stub |

Live settings observed (non-secret): `LLM_PROVIDER=inference`, `MOCK_MODE=false`. No credential values were printed, logged, or written anywhere.

## Code anchors (deployed tree, read first-hand this run)

- `intelx/models/ai_universe_provider.py:44` — `timeout_seconds: float = 60.0` default (REL-045 TUNE 4); `:52` stores it; `:151` `httpx.AsyncClient(timeout=self.timeout_seconds)`.
- `intelx/models/gateway.py:48` — live path constructs `AIUniverseProvider(settings=self.settings)` with no timeout override, so the instantiated provider carries the 60.0 default.
- `intelx/core/settings.py` carries no timeout override for this provider.

## Service state at probe time (recorded, not hidden)

- `IntelX.service` active (running since 2026-12-03 06:07:39 UTC, Main PID 304511) before and after the probe; the probe is read-only against the service (separate process, local stub on an ephemeral port) and changed no deployed state.
- `GET http://127.0.0.1:8005/health` returned **503** at probe time. That is outside this task's acceptance (client-construction timeout), recorded here for the coordinator; the provider-construction and timeout legs above ran in-process against the deployed code and live settings.

## Five states

- implemented: YES (probe + this evidence; no production code change — verification-only task)
- tested: YES (live leg above, 3/3 legs as specified)
- merged: pending peer verdict + merge (author does not merge own PR)
- deployed: N/A (no code change)
- production-verified: pending paired verifier's independent live re-probe

— Muse TP10
