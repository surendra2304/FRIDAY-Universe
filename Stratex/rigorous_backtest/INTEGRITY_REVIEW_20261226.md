# Stratex paper/backtest integrity (review-only)

This package consolidates the four independently reviewed synthetic-mechanics
fixes against the exact pre-change source commit
`5eb075d97b962217d95aca2bb7e1e0a008e47af9`. It is **not** a live trading
release or strategy promotion.

| Corrected defect | Exact prior proof |
|---|---|
| End-of-data forced liquidation reconciles final balance and equity, including costs; invalid nonfinite/negative OHLCV fails closed | 112d9a8594c2ea0fdcbea79a4af43936091b389b / CI 51918373983 |
| Walk-forward ranks only outcomes closed strictly before cutoff; crossing/unresolved outcomes separately counted | d1e18520996a7db40beee7f22ca7d47d845c9b39 / CI 51919207224 |
| MODULE observes opening gaps before unknown intrabar range, conservative stop-first only when the open is between levels | dd852863c038d8559988340ea1eb32c87756ed48 / CI 51920201657 |
| Pooled overlapping or equal-bar trade intervals have no defensible sequential wealth path; descriptive per-trade measures remain separate | e679032bc70c9b51b3f4146ca8bda521200aeed3 / CI 51920432911 |

## Interpretation boundaries

- Synthetic fixture success proves mechanics only, **not** profitability,
  statistical significance, account equity, capital preservation or suitability.
  No real market/account history was fetched or evaluated in this review.
- The legacy FACTORY_ORIGINAL loop is retained for exact historical-selection
  replication. It is not a modern execution model or a recommendation.
- A sequential nonoverlapping closed-trade path assumes full notional in every
  trade. It is hypothetical, not portfolio performance or intrabar drawdown.
  Overlap/equal timestamps, invalid timings, invalid returns and unsupported
  wealth factors make that path unavailable. Pooled expectancy and profit
  factor describe trade outcomes, not deployment of shared capital.
- The fixed fee/slippage model is an assumption; real funding, variable
  liquidity/spread, partial fills, latency, execution venue behavior,
  margin/liquidation and leverage constraints are not independently modeled
  or verified by these tests. Opening-gap execution remains a model, not
  evidence of a live fill.
- Strict fold cutoff prevents the demonstrated future-exit leakage; it does
  not eliminate multiple-testing/data-snooping bias, survivorship bias,
  regime changes, or guarantee independent future performance.
- Existing historical outputs are not regenerated or re-certified. A separate
  approved offline dataset and protocol, explicit portfolio allocation and
  costs, and independently verified evidence would be required before any
  performance evaluation or strategy promotion.
- This package changes no trade job, daemon, database, live account, key,
  order, venue request, runtime configuration or production deployment.

## Reproducibility and rollback

The CI artifact contains a changed-path forward archive, exact preimage source
archive and a manifest of content hashes, along with explicit paths introduced
by the review (remove those paths on rollback). Use only in an isolated
checkout; it is not a production install bundle. The CI checks each carried
file against its exact previously reviewed Git blob and runs the combined
relevant suite with networking disabled.
