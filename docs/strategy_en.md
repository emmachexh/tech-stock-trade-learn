# Multi-Dimensional US Tech Stock Selection and Trend-Breakout Timing Strategy

## 1. Objective

The goal of this strategy is not to predict the daily movement of a single stock. The goal is to build a complete and testable quantitative research workflow.

The core research question is:

```text
If I first select technology stocks with strong business quality,
improving earnings expectations, acceptable news conditions, and a favorable macro regime,
and then use fixed price rules for entry and exit,
can the strategy improve return and risk in historical backtesting?
```

The strategy contains five components:

1. Universe construction
2. Multi-dimensional stock scoring
3. Macro regime filtering
4. Entry and exit timing
5. Backtesting and risk evaluation

## 2. Trading Universe

The first stage focuses on large US technology stocks.

Reasons:

| Reason | Explanation |
|---|---|
| High liquidity | Large technology stocks are easier to trade realistically |
| Rich information | Earnings, news, analyst estimates, and industry data are easier to obtain |
| Clear trends | Technology stocks often show strong directional trends |
| Macro sensitivity | Technology stocks are sensitive to rates, risk appetite, and index trends |

The first-stage test uses three stocks:

| Symbol | Segment |
|---|---|
| MSFT | Large-cap software, cloud computing, AI applications |
| NVDA | AI semiconductors |
| AMAT | Semiconductor equipment and manufacturing cycle |

These three stocks are not the final full universe. They are used to validate the research and backtesting process at the beginning of the project.

## 3. Universe Construction

A broader technology universe can include:

```text
MSFT, AAPL, NVDA, AMD, AVGO, AMAT, LRCX, KLAC,
TXN, ADI, GOOGL, META, CRM, NOW, ADBE, ORCL,
PANW, CRWD, FTNT, ZS
```

Basic filters:

| Filter | Purpose |
|---|---|
| Large market capitalization | Avoid unstable small-cap behavior |
| High average daily trading value | Ensure tradability |
| Complete earnings data | Support fundamental and expectation analysis |
| Sufficient news coverage | Support event analysis |
| No delisting, suspension, or extreme abnormal data | Reduce backtest distortion |

In the first stage, the test is limited to MSFT, NVDA, and AMAT to keep the project manageable.

## 4. Multi-Dimensional Stock Selection

Stock selection should not rely only on technical indicators. The strategy first checks whether a stock deserves to be in the trading pool.

The scoring framework uses five dimensions:

1. Financial performance
2. Earnings expectations
3. News events
4. Macro and industry environment
5. Price trend

### 4.1 Financial Performance

Financial performance measures business quality.

Key indicators:

| Indicator | Meaning |
|---|---|
| Revenue growth | Whether the business is expanding |
| Net income growth | Whether growth converts into profit |
| Gross margin | Product competitiveness and pricing power |
| Free cash flow | Whether the company generates real cash |
| ROE / ROIC | Capital efficiency |
| Leverage ratio | Financial risk |

Scoring logic:

```text
If revenue growth is stable,
margins are not deteriorating,
cash flow is healthy,
and leverage is manageable,
the financial score is high.
```

### 4.2 Earnings Expectations

Earnings expectations measure whether the market's forward-looking view is improving.

Key indicators:

| Indicator | Meaning |
|---|---|
| EPS surprise | Whether earnings beat consensus |
| Revenue surprise | Whether revenue beat consensus |
| Forward guidance | Whether management is optimistic |
| Analyst revisions | Whether institutions are raising forecasts |
| Post-earnings price reaction | Whether the market confirms the news |

Scoring logic:

```text
If the company beats earnings expectations,
guidance does not deteriorate,
analyst revisions are positive,
and the stock does not break down after earnings,
the earnings expectation score is high.
```

If earnings miss expectations, guidance is lowered, or the stock sells off on heavy volume after earnings, the strategy avoids new entries.

### 4.3 News Events

News events are used to confirm the investment logic and avoid major risks.

| News Type | Treatment |
|---|---|
| AI partnerships, product launches, order growth | Positive |
| Strong industry demand | Positive |
| Regulatory investigations, lawsuits, export restrictions | Negative |
| Abnormal management changes | Negative |
| Supply-chain risks | Negative |

The role of news:

```text
Positive news does not automatically trigger a buy,
but major negative news can block new entries or reduce exposure.
```

### 4.4 Macro and Industry Environment

Technology stocks are highly sensitive to the macro regime, so the strategy first checks whether the environment supports tech exposure.

Key indicators:

| Indicator | Meaning |
|---|---|
| QQQ above its 200-day moving average | Long-term tech trend |
| QQQ 20-day momentum | Short-term risk appetite |
| VIX | Market fear level |
| Treasury yield movement | Valuation pressure on growth stocks |
| Semiconductor index trend | Chip-sector environment |

The first-stage macro rule:

```text
If QQQ is above its 200-day moving average,
QQQ 20-day return is above -5%,
and VIX is below 30,
the strategy allows full exposure.

If QQQ is above its 200-day moving average
but short-term momentum or VIX is weaker,
the strategy reduces total exposure to 50%.

If QQQ is below its 200-day moving average,
the strategy holds cash.
```

### 4.5 Price Trend

Price trend confirms whether market participants are actually buying the stock.

Key indicators:

| Indicator | Meaning |
|---|---|
| 20-day momentum | Short-term trend |
| 60-day momentum | Medium-term trend |
| 50-day moving average | Trend health |
| Volume | Whether breakout has participation |

## 5. Composite Score

Each stock receives a composite score.

Weights:

| Dimension | Weight |
|---|---:|
| Financial performance | 30% |
| Earnings expectations | 25% |
| Macro regime | 20% |
| Price trend | 15% |
| News events | 10% |

Formula:

```text
Composite Score =
Financial Score × 30%
+ Earnings Expectation Score × 25%
+ Macro Score × 20%
+ Price Trend Score × 15%
+ News Score × 10%
```

A stock can enter the trading pool when:

```text
Its composite score is high;
there is no major negative news;
the macro regime allows trading;
the price trend is not broken.
```

In the first stage, financial, earnings, and news scores are represented by manually assigned research scores. Later, they can be replaced by dynamic data from real datasets.

## 6. Entry Timing

After a stock is selected, the strategy does not buy immediately. It waits for price confirmation.

The strategy uses a trend-breakout rule.

Every day, it calculates a buy line and a sell line using the previous 5 trading days:

```text
HH = highest high over the previous 5 days
LL = lowest low over the previous 5 days
HC = highest close over the previous 5 days
LC = lowest close over the previous 5 days

Range = max(HH - LC, HC - LL)

Buy Line = Today's open + 0.5 × Range
Sell Line = Today's open - 0.5 × Range
```

Entry conditions:

```text
The stock passes the selection filter;
the macro regime allows risk exposure;
the intraday high breaks above the buy line;
the close is above the 50-day moving average;
volume is at least 80% of its 20-day average.
```

Execution rule:

```text
The signal is confirmed after market close;
the position is entered at the next trading day open.
```

This avoids using future information in the backtest.

## 7. Exit Timing

Exit rules must be fixed in advance.

Exit conditions:

```text
The intraday low breaks below the sell line;
or the close falls below the 20-day moving average;
or the position falls more than 10% from its highest price since entry;
or the macro regime turns negative;
or earnings/news conditions deteriorate significantly.
```

Execution rule:

```text
The exit signal is confirmed after market close;
the position is exited at the next trading day open.
```

The strategy does not try to sell at the exact top. It exits when the trend is damaged.

## 8. Position Management

The first-stage strategy holds at most three stocks.

| Situation | Position |
|---|---:|
| 1 stock triggers | 100% in that stock |
| 2 stocks trigger | 50% each |
| 3 stocks trigger | 33.33% each |
| Macro regime is neutral | Total exposure reduced to 50% |
| Macro regime is negative | 100% cash |

Example:

```text
If MSFT, NVDA, and AMAT all trigger entry signals
and the macro regime is positive,
each stock receives 33.33%.

If only AMAT triggers an entry signal
and the macro regime is positive,
AMAT receives 100%.
```

## 9. Backtesting Process

Daily backtesting process:

```text
Step 1: Load historical daily data.
Step 2: Calculate macro indicators.
Step 3: Calculate each stock's research score.
Step 4: Calculate buy and sell lines.
Step 5: Confirm entry or exit signals after market close.
Step 6: Execute trades at the next trading day open.
Step 7: Deduct transaction costs.
Step 8: Record daily holdings, returns, turnover, and equity curve.
Step 9: Calculate total return, max drawdown, and trade log.
Step 10: Compare against QQQ and equal-weight buy-and-hold.
```

Backtesting principles:

```text
Do not use future data.
Do not assume same-day close execution for signals known only after close.
Include transaction costs.
Record every trade.
Compare against benchmarks.
Do not judge the strategy by one profitable sample only.
```

## 10. One-Month Example Backtest

Example window:

```text
2026-05-26 to 2026-06-26
```

Test symbols:

```text
MSFT, NVDA, AMAT
```

Results:

| Metric | Return |
|---|---:|
| Strategy net return | +17.66% |
| Strategy gross return | +17.95% |
| Max drawdown | -2.84% |
| QQQ buy-and-hold | -2.49% |
| Equal-weight buy-and-hold | +4.02% |

Single-stock comparison:

| Symbol | Strategy Return | Buy-and-Hold Return |
|---|---:|---:|
| MSFT | +3.62% | -14.24% |
| NVDA | +2.68% | -10.71% |
| AMAT | +12.75% | +44.52% |

Main execution points:

| Execution Date | Symbol | Action |
|---|---|---|
| 2026-05-29 | MSFT | Buy |
| 2026-06-02 | NVDA | Buy |
| 2026-06-02 | AMAT | Buy |
| 2026-06-04 | NVDA | Sell |
| 2026-06-08 | MSFT | Sell |
| 2026-06-10 | AMAT | Sell |

As of the close on 2026-06-26, the strategy holds cash.

## 11. Interpretation

During the one-month sample, the strategy generated a net return of +17.66%, outperforming QQQ at -2.49% and equal-weight buy-and-hold at +4.02%.

The result suggests:

```text
The breakout timing rule helped avoid part of the decline in MSFT and NVDA,
while capturing a short-term opportunity in AMAT.
```

However, this result does not prove long-term effectiveness.

Reasons:

```text
The sample is only one month;
the universe contains only three stocks;
technology stocks are highly volatile;
AMAT contributed a large part of the return;
financial, earnings, and news data are not fully dynamic yet.
```

A more rigorous conclusion is:

```text
The first-stage backtest proves that the workflow can run end to end.
It also outperformed the benchmark in the one-month sample.
The next step is to expand the universe, extend the test period,
add real earnings expectation and news data,
and then evaluate whether the strategy is stable.
```

## 12. Future Improvements

| Improvement | Description |
|---|---|
| Expand universe | Move from 3 stocks to 20-50 technology stocks |
| Add real earnings data | Use EPS surprise, revenue surprise, guidance, and analyst revisions |
| Quantify news sentiment | Convert news into positive, neutral, and negative scores |
| Out-of-sample testing | Tune parameters on one period and test on a later period |
| Parameter sensitivity | Test 3-day, 5-day, and 10-day breakout windows |
| Risk budgeting | Limit single-stock losses and portfolio drawdowns |

