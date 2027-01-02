# Stratex historical paper lab

`stratex_paper_lab.py` evaluates the Donchian and ADX/EMA candidates
against one local OHLCV CSV. It is separate from
`paper_forward_runner.py`: it does not create or update experiment configs,
forward signals, paper positions, or forward ledgers. It has no exchange order
client and cannot place Binance testnet or live orders.

## Input contract

The CSV must contain `timestamp,open,high,low,close,volume`. Supply a JSON
sidecar with a SHA-256 digest of the exact CSV bytes and real-data provenance:

```json
{
  "sha256": "<sha256 of candles.csv>",
  "source": "BINANCE_PUBLIC",
  "symbol": "BTCUSDT",
  "timeframe": "1h",
  "requested_start": "2025-01-01",
  "fetched_at_utc": "2026-09-29T00:00:00Z"
}
```

The lab verifies the digest, schema, finite OHLCV values, unique timestamps,
and candle high/low consistency. It sorts rows chronologically. It does not
download data, generate substitute data, or treat test fixtures as results.

## Run

```powershell
python stratex_paper_lab.py `
  --candles D:\research\BTCUSDT_1h.csv `
  --manifest D:\research\BTCUSDT_1h.csv.json `
  --output-dir D:\research\paper-lab-run-001 `
  --strategies donchian20 adx_ema
```

The only output is `paper_lab_report.json` in the requested output directory.
Forward experiment directories are rejected as output locations.

## Simulation rules and limits

Signals use a completed candle close; entry is at the following candle open.
One position at a time is allowed per candidate. Initial risk sizing is 1% of
current realized equity to the signal stop. Binance taker assumptions are
applied to both sides: 10 bps entry and exit fee, 5 bps entry and exit
slippage, and 1 bp spread on each side. Exposure is capped at 1x equity.
Drawdown is marked on completed candle closes while positions are open.
Intrabar stop and target ambiguity is resolved in favor of the stop. Donchian
exits also use the opposite 10-bar channel. Remaining positions close at the
final candle close. Funding is not modeled, so futures performance can be
overstated for positions held through funding intervals.

Results are historical paper research only. They do not establish out-of-
sample profitability, forward validation, or permission to promote or execute
a strategy. Use chronological train/holdout periods and report costs and data
provenance when interpreting results. No performance result is bundled with
the capability.

## Offline walk-forward validation

From Stratex, use the same verified CSV and manifest. Choose window sizes
before inspecting returns. Reserve fresh data if you later change the rules.

```sh
python demo_validation.py --candles candles.csv --manifest candles.csv.json \
  --folds 3 --test-bars 500 --holdout-bars 1000
```

The command prints JSON to stdout. Inspect `passed` for the research verdict.
Ranges use zero-based row numbers with exclusive ends. The initial training
prefix needs at least 256 bars. Each successive fit adds the preceding test
window. The final fit uses all rows preceding the reserved holdout. Each
segment starts flat with fresh capital and can use earlier indicator history.
The first possible entry follows the first completed signal bar in the segment.

Training ranks eligible strategy and stop-risk combinations (0.5% and 1%)
by net return minus maximum drawdown in percentage points, preferring lower
risk on ties. Eligibility requires five trades, positive net P&L and at most
5% drawdown. Every test and the holdout must independently meet those
thresholds under both cost scenarios. A window fails if no candidate qualifies.
Stress triples slippage and spread, raising equal-notional round-trip friction
from 32 to 56 bps. These fixed assumptions omit funding and market impact.
The thresholds are screening choices and provide no statistical guarantee.
