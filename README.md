# Tech Stock Trade Learn

This repository contains a beginner-friendly quantitative trading project for US technology stocks.

The project demonstrates a complete workflow:

1. Build a technology stock universe.
2. Select stocks using fundamentals, earnings expectations, news, macro conditions, and price trend.
3. Generate entry and exit timing with a trend-breakout rule.
4. Backtest the strategy with next-open execution and transaction costs.
5. Compare the strategy against QQQ and equal-weight buy-and-hold.

## Files

| File | Description |
|---|---|
| `docs/strategy_zh.md` | Detailed Chinese strategy document |
| `docs/strategy_en.md` | Detailed English strategy document |
| `src/tech_stock_backtest.py` | Python backtest script |
| `requirements.txt` | Python dependencies |

## First Test Universe

The first-stage test uses three US technology stocks:

| Symbol | Segment |
|---|---|
| MSFT | Cloud, software, AI applications |
| NVDA | AI semiconductors |
| AMAT | Semiconductor equipment |

## Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the default one-month backtest:

```bash
python src/tech_stock_backtest.py
```

Run a custom window:

```bash
python src/tech_stock_backtest.py --months 3
```

## Default Strategy Rules

- Signals are confirmed after market close.
- Trades are executed at the next trading day open.
- The strategy uses adjusted open, high, low, and close prices.
- Transaction cost is set to 5 bps per one-way trade.
- Maximum holdings: 3 stocks.
- Macro exposure is based on QQQ trend, QQQ short-term momentum, and VIX.

## Latest Example Result

For the example window from `2026-05-26` to `2026-06-26`:

| Metric | Result |
|---|---:|
| Strategy net return | +17.66% |
| Strategy gross return | +17.95% |
| Max drawdown | -2.84% |
| QQQ buy-and-hold | -2.49% |
| Equal-weight buy-and-hold | +4.02% |

This is a learning project, not investment advice. A one-month result is only a process check. It does not prove that the strategy is long-term effective.

