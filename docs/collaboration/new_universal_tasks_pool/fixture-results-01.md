# Isolated execution results 01

Checked on 2026-12-10 against source snapshot `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`, except the explicitly named fix revision. Local fixtures used disposable input and no live agent, exchange, owner account, or publisher.

## Implemented: UTP-094 (Stratex)

[Fix revision c186a113](https://github.com/surendra2304/FRIDAY-Universe/commit/c186a113359a4fbca0daf882757f37ab5b10a5f6) is on branch `dot/fix-demo-archive-close-20261210`. The read-only archive close guard accepts equivalent known historical side spellings without broadening matching to other positions or times. The same 10 synthetic archive regressions had four failures against the parent revision and passed 10/10 against the fix. The fixture ledger was unchanged. Scope: offline component only. No broker request, order, production data, or deploy. Re-run with `python3 Stratex/tests/test_fill_ledger_archived_side.py` from the fix checkout.

## Other components assessed, not implemented or accepted on this evidence

| Agent | Passing cases | Actual scope | Not proved |
|---|---:|---|---|
| FRIDAY | 3 | Voice metric scorer, including absent and slow results | Microphone, playback, speech accuracy, interruption or room latency |
| Forge | 4 | Local verdict derivation | Running, delivering or rolling back tools |
| Futuris | 4 | Synthetic calibration and scoring math | Forecast freshness, providers or real holdout accuracy |
| Sentinel | 4 | Local policy classification | Approval and dispatch paths |
| Inference | 4 | Capability contract parsing | Real routing or fallback through models |
| Memora | 6 | Python visibility and mutation decisions with fake loaded records | Database filtering, persistence or restart behavior |
| Cortex | 3 | Local decision function with an in-memory log | HTTP app, CRM or durable state |
| IntelX | 19 | Watch engine with a fake provider, including local deduplication and outbox behavior | Live sources or delivered notifications |
| VyralX | 9 | QA controls with a fake command runner | Rendering or publication; one app-configuration check was deliberately not run |

The next evidence threshold is a full staged workflow via the normal entry point. Check both result and safe failure (for example, reconnect/retry without a duplicate action), then record the revision, receipt and observable output. A component pass does not close an owner workflow or clear a source/authority hold.
