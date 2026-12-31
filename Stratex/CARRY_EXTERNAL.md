# FU-X164 · Separate-market test for lower turnover

Only test the simplest funding strategy and its mandatory controls. Lock the FU-X161 model before inspecting results. Use eight isolated 550 USDT reserves, at most 75 USDT on each matched leg, 5,000 initial simulated USDT per study, the same lagged 30-day funding score, discount and collateral exits, minute risk bounds and adverse execution scenarios. Compare against the original seven-day exit and passive hedges. No optimizing, reallocating after results or live trades.

Freeze the 33 symbols in carry_external_filters.json. At the December 31 metadata snapshot each had a currently tradable spot market with the same base asset as a currently tradable USDT perpetual listed before 2022. None appeared in the local prior futures kline archive or the recent demo entry cohort. Current listing and coverage criteria can cause survivorship bias. These assets share calendar exposure with previous experiments.

In alphabetical order, retain the first twelve with exactly one payment within the first second of every eight-hour UTC boundary from January 2024 through November 2026, inclusive. Use only the public settlement timestamps to choose. Keep a witness for every exclusion before the twelfth qualifying symbol. Stop selection if fewer than twelve exist and evaluate all eligible names then. A panel of fewer than eight is insufficient. A request failure is never grounds for substituting a later symbol. Keep the selected list fixed even if later price validation fails. Require historical Binance Vision ZIP checksums, a complete four-hour spot, perpetual and mark grid and the same funding calendar in the monthly archives. Keep daily archive supplements explicit. Reject all unexplained holes.

Require 100 completed hedges in the panel, positive results in every year, profit factor at least 1.2, net greater than both controls and positive after removing the best two trades. Require less than 5% drawdown, less than 3% daily loss and no halt. Both stressed delays must pass. Distinct simulations or markets cannot be pooled to fill the trade count. Use annual cash decomposition and blind replication of the pinned report. No results count as demo P&L.

## Reproduction

Run `python carry_external.py data minutes result.json` from Stratex. Compare with carry_external_results.json. The adjacent JSONL file records every simulated episode and must be kept separate by scenario. No credentials or venue account needed.

* Use the published marketplace filters in carry_external_filters.json and the complete sequence of public fundingTime timestamps for each examined symbol. Store each compact JSON list in a gzip file under data/calendar with the name and compressed-byte digest in carry_external_calendar.json. The source endpoint is Binance USDT futures fundingRate. Paginate from January 1, 2024 UTC through the last millisecond of November 30, 2026. Market choice consumes only timestamps. Use the final listed time plus one millisecond as the next start.
* Store Binance Vision ZIPs in data/spot, data/klines, data/markPriceKlines and data/fundingRate as specified by carry_external_files.json. Check each original ZIP against its published checksum. The 1,680 monthly files cover twelve markets and 35 months. Twelve additional daily mark files restore the omitted June 29, 2026 interval. All grids must reconcile.
* The minute archive uses the same compact gzipped OHLC format as FU-X156. For a fresh capture use a separate copy with no carry_external_minutes.json and pass `--capture`. The offline path checks digests and the complete set of requests against the pinned run.

The check in verify_cash independently reconstructs each episode with decimal arithmetic, including adverse funding, entry and exit costs, leg prices and simultaneous slot limits. It does not constitute a separate reviewer or prove executable trades. Spot and derivatives trading limits are modern snapshots. Earlier contract availability, combined leg fills, latency and spot fee settlement in base assets remain uncertain.

## Results

After scanning 22 calendars, twelve markets qualified. All three policies ran on those same twelve. In each row below, net includes the modeled cost of both legs. Each scenario starts with 5,000 simulated USDT. Years use marked equity. The 2026 period ends November 30.

|Exit and costs|Hedges|Net USDT|2024|2025|2026|PF|DD %|
|---|---:|---:|---:|---:|---:|---:|---:|
|Reduced turnover, base|133|95.14|75.52|15.56|4.06|6.64|3.58|
|Reduced turnover, stress|133|44.08|67.04|−0.43|−22.53|2.00|3.79|
|Reduced turnover, delayed stress|133|44.91|66.83|1.00|−22.92|2.04|3.79|
|Original, stress|202|24.70|64.16|−12.56|−26.90|1.40|3.91|
|Passive, stress|8|9.89|31.08|−13.47|−7.72|1.85|3.94|

The candidate failed the annual requirement at both delays. In 2026 the first stress run earned 5.03 on basis and 19.01 in net funding before an 11.88 adverse funding adjustment. Fees cost 15.77 and slippage cost 18.92. Even eliminating all modeled slippage would leave a negative result on that path under doubled debits. The counts for repeated scenarios share trades. None count toward forward demo performance.
