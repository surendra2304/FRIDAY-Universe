# UTP-162: full named offline fixture passed through the Inference gateway

[Reproducible runner](scenarios/utp_162_gateway_cancel.py) exercises the actual HardenedGateway, RequestDeduper, safe response cache and budget ledger at source revision `5b2a4b7a9e57716e69e03e74e2cf933ce83b4b17`. Use `PYTHONPATH=<repo>/Inference python scenarios/utp_162_gateway_cancel.py` from this pool. The isolated run used 18 remote-verified source files in a fresh minimal package, empty credentials, local provider fixture and network denied during execution.

| Scenario | Observed |
|---|---|
| Two callers share one request; one is cancelled | One provider start, the other caller receives the only completion, one charge in the synthetic ledger, and a later identical call is served from cache. |
| Both callers cancel | Exactly one provider start and cancel, zero completion, no in-flight entry, synthetic reservation fully returned. |
| A later identical request follows the cancelled job | A new provider call completes, no stale successful cache entry is reused, one charge, and only the new answer feeds a later cache hit. |

Three cache observations and both synthetic reservation checks passed. This completes the scope of this task's **named offline acceptance fixture**. It is not new product code or production verification and used no real provider or spend.
