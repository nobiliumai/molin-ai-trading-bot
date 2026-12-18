# BTC/USD Trading Bot | Market Recovery Strategy

## Project Overview

An automated Bitcoin paper-trading application developed for the Molin AI Founding Country Manager recruitment challenge.

The application retrieves recent BTC/USD market data from Coinbase, executes a rule-based trading strategy, calculates transaction costs and generates a financial performance dashboard.

The objective was to deliver a functional, reproducible solution through rapid experimentation, AI-assisted development and data-driven decision-making.

## Demonstrated Results

The recorded simulation covers December 17-18, 2026, from 10:03 UTC to 10:03 UTC.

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
| Benchmark outperformance | +2.495 percentage points |
| Maximum drawdown | 1.661% |
| Remaining BTC | 0 |
| Automated tests | 8/8 passed |

All financial acceptance conditions were satisfied in this recorded simulation.

The original results, transaction ledger and dashboard are available in the evidence directory.

## Quick Start

Requirements:

- Python 3.10 or newer
- Internet connection
- No external Python packages
- No API credentials
- No real funds

macOS:

    python3 bot_v04.py --out output_v04

Windows:

    python bot_v04.py --out output_v04

Open the generated output_v04/report.html file in a web browser.

Each execution retrieves the latest completed market data and calculates a new simulation result.

## Trading Strategy

The Market Recovery strategy identifies potential recovery opportunities following market declines and short-term corrections.

The approach focuses on:

- Confirmed entry signals
- Reduced unnecessary trading activity
- Transaction cost awareness
- Controlled holding periods
- Rule-based position exits
- Complete position liquidation

Trading decisions use previously available market information rather than future prices.

Transaction fees of 0.1% are applied to both purchases and sales.

## Development and Experimentation

The project followed an iterative development approach:

1. Establish a functional trading engine and accounting model.
2. Evaluate momentum, mean-reversion and adaptive strategies.
3. Identify excessive trading frequency and transaction costs.
4. Introduce stronger entry filters and trading frequency controls.
5. Develop and validate the Market Recovery strategy.
6. Execute the final simulation using recent Coinbase market data.

Historical experimentation demonstrated that reducing unnecessary transactions materially improved performance.

Detailed research findings are documented in Molin_v04_Experiment_Report.md.

## Quality Assurance

Run the automated tests:

macOS:

    python3 -m unittest -v test_bot_v04.py

Windows:

    python -m unittest -v test_bot_v04.py

The eight automated tests cover:

- Financial accounting
- Benchmark calculation
- Trading limits and cooldown periods
- Flat market behaviour
- Mandatory position liquidation
- Missing market data
- Look-ahead bias prevention
- Historical signal integrity

All eight automated tests passed on Windows and on a clean GitHub Actions macOS runner. The macOS integration test also successfully retrieved Coinbase market data and completed a profitable replay (+0.884%, six completed trades, zero remaining BTC), ending December 18, 2026 at 10:21 UTC.

## AI-Assisted Development

ChatGPT was used as an AI development partner for implementation, strategy exploration, debugging, test generation and documentation.

I executed the application locally, collected market data, reviewed experiment results, validated the generated outputs and prepared the final deliverable.

The workflow combined AI-assisted implementation with human oversight and empirical validation.

## Repository Structure

- bot.py: Initial trading engine
- bot_v03.py: Filtered strategy experiments
- bot_v04.py: Final Market Recovery implementation
- test_bot.py: Initial automated tests
- test_bot_v04.py: Final validation tests
- Molin_v04_Experiment_Report.md: Research findings
- evidence/report.html: Recorded performance dashboard
- evidence/results.json: Recorded simulation results
- evidence/trades.csv: Transaction ledger

## Limitations

This application is a historical paper-trading simulation, not a live execution system.

Historical research showed variable profitability across different market conditions. The recorded profitable result does not guarantee profitability on subsequent executions.

Execution prices are approximated using candle data. Real-world spreads, liquidity constraints and additional slippage may affect actual trading performance.

The application is designed for cross-platform Python compatibility. Execution on macOS has been verified through GitHub Actions using Python 3.12.

## Conclusion

The project demonstrates rapid AI-assisted product development, systematic experimentation, financial analysis, automated quality assurance and delivery of a reproducible working application.

