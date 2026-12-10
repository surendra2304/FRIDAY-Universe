# UTP-003: bounded Inference gateway execution

Partial offline acceptance recorded against [the implementation and tests](https://github.com/surendra2304/FRIDAY-Universe/commit/1d39d6426daffce9ab6b833b961dc81f9bc0a349). The real local gateway ran with a deterministic provider fixture; sockets were disabled.

- Three staged tests passed. Plain and structured requests report the actual provider/model. A slow fixture cancels at the caller's deadline instead of stacking request windows and retry backoff; its synthetic budget reservation is released. Provider errors return a stable typed failure, without the underlying provider error chained to the caller.
- Before the patch, the slow call exceeded the deadline and the raw synthetic provider message reached the caller. The 12-request mixed-capability fixture still accounted for ten successful results, one timeout, and one schema rejection.
- This covers the typed-error path, not cross-provider fallback or FRIDAY's deployed route. No live model, account, keys, production traffic, or deployment were used.
