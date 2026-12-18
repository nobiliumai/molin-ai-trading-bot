# BTC/USD paper replay - v0.4 experiment record

## Scope and reproducibility

Dataset: 40,320 contiguous one-minute BTC/USD Coinbase candles, supplied by the candidate, covering 2026-11-19 09:49 UTC inclusive to 2026-12-17 09:49 UTC exclusive. No missing timestamps or invalid prices were found. The latest 24-hour submission window was not supplied or used during v0.4 development.

All windows are disjoint 24-hour simulations with $10,000 initial cash, 0.1% fee at entry and exit, long-only positions, no leverage, signals from completed candles and execution at the next open. An entry cannot be made in the final 15 minutes. A remaining open position is liquidated at the final candle's open. No artificial trades to satisfy the minimum count.

The first 14 days were used for research and selecting a strategy. The final 14 days were used to evaluate the selected v0.4 strategy after freezing it. Some aggregate baseline results on recent, slightly shifted windows were known from v0.3; this is a historical evaluation of a newly selected strategy, not an untouched prospective trial. Multiple configurations were explored in development, so development performance is optimistically selected and must not be interpreted as expected future returns.

## What was tried

- v0.2: short-horizon momentum, mean reversion and adaptive combinations. First candidate run: -9.50% net, 53 trades, $1,020.81 fees. All three failed each of seven prior test windows.
- v0.3: filtered breakout, filtered rebound and trend pullback, tested across 14 prior windows. Breakout was best by acceptance rate (1/14, median -1.41%, median 6.5 trades). Rebound median -1.25%, but 0/14 passes; trend pullback 0/14 and median -2.27%.
- v0.4 development research: tested 36 entry/exit configurations from 12 single-entry rules, then 30 combinations of recovery/trend signals and exit profiles, then 27 additional exit comparisons (some repeated earlier configurations), plus 10 equal-allocation parallel-sleeve combinations for exploratory comparison. Many failed due to fees, false recovery signals or insufficient trades. No configurations were chosen based on the latest 24 hours. The selected single-position approach offered a positive development median while retaining a median of at least five trades and avoiding parallel-sleeve complexity.

## Selected fixed strategy

Recovery v0.4 buys on any of four causal signals: failed breakdown, volatility recovery, pullback in a positive moving-average trend, or a reclaim of previous support. All use trailing completed minute closes. It exits when the prior close indicates approximately +1.0% gain or -0.75% loss versus entry, after 90 minutes, or at the last available execution opportunity. Fills occur at the following open; actual exits can differ from thresholds. There is a 25-minute cooldown, a maximum of 10 completed trades per window, and no new entries in the final 15 minutes.

## Measured results (net of fees)

| Dataset | Passed all rules | Positive return windows | Median net return | Median trades | Median fees |
|---|---:|---:|---:|---:|---:|
| Development (14) | 4/14 | 8/14 | +0.191% | 5.5 | $109.82 |
| Subsequent historical evaluation (14) | 2/14 | 2/14 | -2.191% | 8.5 | $168.20 |
| All (28) | 6/28 | 10/28 | -0.661% | 7.0 | $140.35 |

The selected rule did NOT demonstrate robust profitability. Its subsequent historical evaluation was poor. The final recorded simulation passed all financial acceptance criteria, delivering a net return of +0.884% across six completed trades. All 28 model outputs were cross-checked against the research implementation to ensure identical returns, trade counts and fees, final zero BTC, the ten-trade cap and cash reconciliation. No future-price influence was found in the tested scenarios. This does not constitute a complete proof of all real-market execution conditions.

A universal profit guarantee is impossible for a long-only strategy required to make at least five fee-paying trades in every arbitrary 24-hour market window: on a constant-price market, fees necessarily make the result negative. This is a paper simulation, not live investment performance. No spread, slippage or liquidity model is included in the baseline.

## Final Demonstrated Results

Recorded simulation: December 17-18, 2026, 10:03 UTC.

| Metric | Result |
|---|---:|
| Initial capital | $10,000.00 |
| Final balance | $10,088.40 |
| Net profit | $88.40 |
| Net return | +0.884% |
| Completed trades | 6 |
| Profitable trades | 4 |
| Transaction fees | $120.08 |
| Buy & Hold return | -1.611% |
| Maximum drawdown | 1.661% |
| Remaining BTC | 0 |
| Automated tests | 8/8 passed |

Financial acceptance criteria: PASS for the recorded window.

The final implementation and supporting evidence are included in the repository.

The main engineering achievement was reducing excessive trading activity and transaction costs through systematic experimentation.

The recorded result demonstrates successful execution under the observed market conditions. Profitability remains market-dependent.

