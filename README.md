# Tech Stock Trade Learn

This repository contains a first-stage research prototype for systematic US technology stock selection and trend timing.

The project is not presented as a mature live-trading strategy. Its purpose is to demonstrate a reusable quantitative research workflow:

1. Define a tradable technology stock universe.
2. Build stock-selection factors from financial quality, earnings expectations, price momentum, volume interest, and news risk.
3. Use the macro regime as a portfolio-level exposure filter rather than a single-stock score.
4. Generate entry and exit signals with a trend-breakout timing rule.
5. Apply conservative position sizing, next-open execution, and transaction costs.
6. Evaluate whether the process is worth expanding with longer history, a larger universe, and out-of-sample testing.

## Files

| File | Description |
|---|---|
| `docs/strategy_zh.md` | Detailed Chinese research framework |
| `docs/strategy_en.md` | Detailed English research framework |
| `src/tech_stock_backtest.py` | Python backtest prototype |
| `requirements.txt` | Python dependencies |

## Current Scope

The first-stage sample uses three US technology stocks:

| Symbol | Segment |
|---|---|
| MSFT | Large-cap software, cloud, AI applications |
| NVDA | AI semiconductors |
| AMAT | Semiconductor equipment |

This small sample is only used to validate the workflow. A formal version should expand to 20-50 highly liquid technology stocks, such as selected Nasdaq 100 technology names, XLK constituents, SMH constituents, or large-cap technology stocks that pass liquidity and data-quality filters.

## Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the default one-month prototype backtest:

```bash
python src/tech_stock_backtest.py
```

Run a custom result window:

```bash
python src/tech_stock_backtest.py --months 3
```

## Current Prototype Rules

- Signals are confirmed after market close.
- Trades are executed at the next trading day open.
- The strategy uses adjusted open, high, low, and close prices.
- Transaction cost is set to 5 bps per one-way trade.
- Macro regime controls total portfolio exposure.
- Stock scoring excludes macro and ranks individual stocks only.
- Maximum target slots: 5.
- Effective single-stock weight in the current code is about 20% under full exposure.
- The first-stage financial, earnings, and news scores are placeholders and should be replaced by point-in-time data.

## One-Month Workflow Check

For the sample window from `2026-05-26` to `2026-06-26`, after conservative position sizing:

| Metric | Result |
|---|---:|
| Strategy net return | +1.49% |
| Strategy gross return | +1.53% |
| Max drawdown | -0.49% |
| QQQ buy-and-hold | -2.49% |
| Equal-weight MSFT/NVDA/AMAT buy-and-hold | +4.02% |
| Beta to QQQ | 0.03 |

This result should be interpreted as a workflow check, not proof of stable alpha. The current sample is only one month, contains only three stocks, and still uses placeholder research scores. The next research step is to expand the universe, extend the backtest period, replace manual scores with point-in-time factors, and run out-of-sample robustness tests.

