# FU-X106 · Segregated cash-and-carry test

## Frozen rules

Test BTCUSDT, ETHUSDT and SOLUSDT separately over 2024, 2025 and January–November 2026. These are historical stress windows, not prospective returns. The HA study used the futures data. Matched public Binance spot archives are new inputs. This separate experiment does not change RD-017 or its proof clock.

Start each window with 10,000 simulated USDT. Buy spot equal to 25% of capital and sell the same coin quantity in the perpetual contract at the first four-hour open. Round down in coin units to 0.001 BTC, 0.001 ETH or 0.01 SOL. Leave remaining USDT after spot costs on the futures side. No borrowing, transfers, compounding or reinvestment. Receive positive short funding, pay negative funding. No payment on entry. Price settlements with the four-hour mark open. Mark both sides to executable closes net of unwinding costs. Close on the last bar with both sets of exit costs.

Use the RD-017 fee assumptions, 10 bps spot and 5 bps futures per side, plus 2 bps slippage per side. Stress slippage to 6 bps per side and double funding debits. Model the maintenance requirement at 1% of mark notional plus exit friction. If the futures high mark exhausts segregated collateral, fail the window and do not report an achievable final return. When the mark close reaches 2.5 times the initial futures price, unwind at the next open after accounting for any boundary settlement. Never re-enter in that window.

Compare with holding USDT at zero interest. Require every stressed window to beat cash, stay within 5% marked drawdown and avoid a maintenance breach before considering a general paper trial. Publish every window including failures. No optimization, no orders and no selection of winners using this sample. Historical proxies cannot establish simultaneous fills, liquidity, basis risk between bars, exchange availability or forward profitability.
