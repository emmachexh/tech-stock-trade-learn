# Systematic Stock Selection and Trend Timing Framework for US Technology Stocks: First-Stage Prototype

## 1. Project Positioning and Research Objective

This project is not intended to prove that a mature live-trading strategy has already been built. Its purpose is to build a reusable systematic equity research framework.

The core research question is:

```text
Within US technology stocks, if I first select stocks using fundamentals,
earnings expectations, news events, price trend, and volume data,
and then trade them with fixed trend-breakout rules,
can the framework improve risk-adjusted returns and reduce drawdowns over a longer historical period?
```

The current version is a first-stage prototype. It is mainly used to validate whether the research workflow is complete, including universe definition, factor construction, signal generation, trade execution, backtest evaluation, and risk analysis.

The framework can be summarized as:

```text
Stock Selection -> Macro Regime Filter -> Entry/Exit Timing -> Risk Control -> Backtest Evaluation
```

## 2. Current Scope and Limitations

The current version is a learning-oriented research prototype. It should not be interpreted as a validated trading strategy.

Main limitations:

- The sample backtest window is only `2026-05-26` to `2026-06-26`.
- The stock sample contains only `MSFT`, `NVDA`, and `AMAT`.
- Financial, earnings expectation, and news scores are still based mainly on manual research judgment.
- Multi-year backtesting, out-of-sample testing, and parameter sensitivity analysis have not been completed.
- The current result mainly proves that the workflow can run end to end. It does not prove long-term strategy stability.

The more accurate positioning of this document is:

```text
A first-stage systematic stock strategy research framework, not a mature trading strategy presentation.
```

## 3. Market and Universe

### 3.1 First-Stage Sample

The first-stage sample uses `MSFT`, `NVDA`, and `AMAT` to validate the workflow.

| Symbol | Segment | Reason |
|---|---|---|
| MSFT | Large-cap software, cloud, AI applications | High liquidity, stable business, rich earnings and news coverage |
| NVDA | AI semiconductors | Highly sensitive to earnings expectations and market risk appetite |
| AMAT | Semiconductor equipment | Represents the semiconductor capital expenditure cycle |

These three stocks are only used to validate the research process. They are not the final full universe.

### 3.2 Future Full Universe

A formal version should not rely on only three stocks. It should expand to 20-50 highly liquid US technology stocks, such as:

- technology names in the Nasdaq 100;
- XLK constituents;
- SMH constituents;
- large-cap technology stocks that pass market-cap and liquidity filters.

Suggested filters:

| Filter | Suggested Standard | Purpose |
|---|---:|---|
| Market capitalization | Above USD 10 billion | Avoid unstable small-cap behavior |
| Average daily trading value | 60-day average above USD 100 million | Ensure tradability |
| Data completeness | At least 3-5 years of price and earnings data | Support long-horizon backtesting |
| Liquidity | Relatively tight bid-ask spread | Reduce trading friction |
| Single-name risk | Exclude major M&A, delisting risk, and extreme abnormal stocks | Reduce non-strategy risk |

## 4. Overall Framework

The framework contains three decision layers and two evaluation layers:

| Layer | Function | Description |
|---|---|---|
| Stock selection | Select attractive stocks | Use financial quality, earnings expectations, price momentum, volume interest, and news risk |
| Macro regime filter | Decide total portfolio exposure | Use QQQ, VIX, and short-term momentum to classify risk-on, neutral, and risk-off regimes |
| Trade timing | Decide exact entry and exit points | Use trend breakout, moving averages, volume, and stop rules |
| Risk control | Control single-name and portfolio risk | Limit position size, drawdown, and macro exposure |
| Backtest evaluation | Decide whether the idea deserves further research | Compare against QQQ, equal-weight portfolios, ablation tests, and out-of-sample results |

## 5. Stock Selection Layer: Factor Definitions and Scoring

The stock selection layer is used only for ranking individual stocks. The macro regime is not included in the single-stock score; it is applied later as a portfolio-level exposure filter.

Each factor should satisfy four requirements:

```text
Clear data source;
clear calculation formula;
standardized within the stock universe;
point-in-time data to avoid look-ahead bias.
```

In the first-stage prototype, financial, earnings, and news scores can be approximated with manual research scores. In later versions, they should be replaced by point-in-time data available at the time of each decision.

### 5.1 Financial Quality Factor

| Indicator | Calculation | Direction |
|---|---|---|
| Revenue growth | Latest quarter revenue YoY growth | Higher is better |
| Net income growth | Latest quarter net income YoY growth | Higher is better |
| Gross margin change | Current gross margin - prior-year gross margin | Higher is better |
| Free cash flow margin | Free Cash Flow / Revenue | Higher is better |
| ROIC / ROE | Profit relative to invested capital or equity | Higher is better |
| Debt ratio | Total Debt / Total Assets | Lower is better |

Suggested scoring method:

```text
Financial Score =
average(
  z(Revenue Growth),
  z(Net Income Growth),
  z(FCF Margin),
  z(ROIC),
  -z(Debt Ratio)
)
```

Positive indicators use higher z-scores. Negative indicators, such as debt ratio, are multiplied by `-1`.

### 5.2 Earnings Expectation Factor

The earnings expectation layer focuses on changes in forward-looking market expectations, not only historical results.

| Indicator | Calculation | Direction |
|---|---|---|
| EPS Surprise | Actual EPS / Consensus EPS - 1 | Higher is better |
| Revenue Surprise | Actual Revenue / Consensus Revenue - 1 | Higher is better |
| Forward EPS Revision | Change in next-12-month EPS estimates | Higher is better |
| Analyst Upgrade Ratio | Number of upgrades / total rating changes | Higher is better |
| Guidance Change | Company guidance raised or lowered | Upward guidance is positive; downward guidance is negative |

Important principle:

```text
Earnings expectation data must be the data available at the announcement time.
Using later revised data would create look-ahead bias.
```

### 5.3 News Risk Factor

News events are better used as risk filters than as standalone buy signals.

The first-stage prototype can manually label major positive or negative news. Later versions can use news sentiment scores or event tags.

| News Type | Treatment |
|---|---|
| Major regulation, litigation, export restrictions | Reduce score or block new entries |
| Negative post-earnings guidance | Block new entries |
| AI partnership, order growth, product launch | Positive, but must be confirmed by price action |
| Market rumor | Not used as a standalone buy signal |
| Supply-chain risk | Reduce score or reduce exposure |

### 5.4 Price Momentum and Volume Factors

| Indicator | Calculation | Direction |
|---|---|---|
| 20-day momentum | Close / Close_20d_ago - 1 | Higher is better |
| 60-day momentum | Close / Close_60d_ago - 1 | Higher is better |
| 50-day moving average status | Whether close is above MA50 | Above MA50 is better |
| Volume interest | Volume / 20-day average volume - 1 | Moderate volume expansion is better |

### 5.5 Stock Selection Score

The stock selection score is used only for ranking stocks:

| Dimension | Weight |
|---|---:|
| Financial quality | 30% |
| Earnings expectations / analyst revisions | 25% |
| Price momentum | 25% |
| Volume interest | 10% |
| News risk adjustment | 10% |

Formula:

```text
Stock Selection Score =
Financial Quality × 30%
+ Earnings Expectation × 25%
+ Price Momentum × 25%
+ Volume Interest × 10%
+ News Risk Adjustment × 10%
```

A stock can enter the trading candidate pool when:

```text
Its composite ranking is in the top 30% of the universe;
there is no major negative news;
earnings expectations have not deteriorated materially;
the price trend is not clearly broken.
```

## 6. Macro Regime Filter

The macro regime does not rank individual stocks. It controls total portfolio exposure.

| Macro Regime | Condition | Total Exposure |
|---|---|---:|
| Risk-on | QQQ > MA200, VIX < 20, QQQ 20-day return > 0 | 80%-100% |
| Neutral | QQQ > MA200, but VIX is 20-30 or short-term momentum is weaker | 30%-50% |
| Risk-off | QQQ < MA200 or VIX > 30 | 0%-20% or cash |

The first-stage code uses a simplified implementation:

```text
risk-on: gross exposure = 100%
neutral: gross exposure = 50%
risk-off: gross exposure = 0%
```

## 7. Entry Rules

The strategy uses trend breakout for entry timing.

Each day, the buy line and sell line are calculated from the previous 5 trading days:

```text
HH = highest high over the previous 5 days
LL = lowest low over the previous 5 days
HC = highest close over the previous 5 days
LC = lowest close over the previous 5 days

Range = max(HH - LC, HC - LL)

Buy Line = Today's Open + 0.5 × Range
Sell Line = Today's Open - 0.5 × Range
```

Signal timing:

```text
After each market close, the strategy checks the completed OHLCV data for that day.
If the intraday high breaks above the buy line and the close still confirms the trend,
the breakout is considered valid.
The trade is executed at the next trading day open, not at the same-day breakout price.
```

Entry conditions:

1. The stock ranks in the top 30% of the universe.
2. The macro regime is risk-on or neutral.
3. The intraday high breaks above the buy line.
4. The close is above MA50.
5. Volume is at least 80% of its 20-day average.
6. The single-day return is no more than 8%, avoiding extreme chase entries.
7. The position is entered at the next trading day open.

A stricter version can additionally require:

```text
close above the buy line;
or close above the open;
or volume above the 20-day average.
```

## 8. Exit Rules

Exit rules are grouped into four categories.

### 8.1 Technical Exit

```text
Close falls below MA20;
or intraday low breaks below the sell line;
or the breakout quickly fails.
```

### 8.2 Risk Exit

```text
The position falls 8%-10% from its highest price since entry;
or a single position loses more than 5%-7%;
or single-stock volatility rises sharply.
```

### 8.3 Fundamental / Event Exit

```text
Earnings miss expectations;
company guidance is lowered;
major regulatory, litigation, or supply-chain risk appears.
```

### 8.4 Macro Exit

```text
QQQ falls below MA200;
VIX rises above 30;
QQQ 20-day return falls below -5%.
```

Execution rule:

```text
The exit signal is confirmed after market close;
the position is exited at the next trading day open.
```

## 9. Position Management

An early first-stage version used simple equal-weight allocation. A formal research framework should not allow 100% single-stock exposure.

Suggested rules:

| Item | Rule |
|---|---|
| Maximum single-stock weight | No more than 20%-30% |
| Maximum number of holdings | 5-10 stocks |
| Only one stock triggers | Allocate only up to the single-stock cap and keep the rest in cash |
| Neutral macro regime | Total exposure capped at 30%-50% |
| Risk-off macro regime | Cash or at most very low exposure |
| Portfolio drawdown exceeds threshold | Reduce total risk exposure |

Current simplified implementation:

```text
maximum target slots = 5;
in risk-on, each slot receives about 20%;
if only one stock triggers, only about 20% is invested and the rest remains cash;
in neutral, each slot receives about 10%;
in risk-off, the strategy holds cash.
```

## 10. Backtesting Method

### 10.1 Daily Process

```text
Step 1: Load historical daily data.
Step 2: Calculate stock-selection factors.
Step 3: Calculate the macro regime.
Step 4: Calculate trend-breakout buy and sell lines.
Step 5: Confirm entry or exit signals after market close.
Step 6: Execute trades at the next trading day open.
Step 7: Deduct transaction costs.
Step 8: Record daily positions, returns, turnover, and equity curve.
Step 9: Calculate return, drawdown, risk metrics, and trade logs.
Step 10: Compare against QQQ, equal-weight portfolios, and ablation variants.
```

### 10.2 Formal Backtest Design

The current repository contains only a first-stage sample backtest. A formal study should use a longer window:

```text
Suggested period: 2018-01-01 to 2026-06-26
```

This period covers:

- 2018 rate hikes and technology-stock volatility;
- the 2020 COVID shock;
- the 2021 technology bull market;
- the 2022 rate-hike bear market;
- the 2023-2024 AI rally;
- the latest 2025-2026 market phase.

Sample split:

| Stage | Period | Purpose |
|---|---|---|
| In-sample | 2018-2022 | Parameter selection and initial validation |
| Out-of-sample | 2023-2026 | Out-of-sample testing |
| Rolling test | Updated every year | Stability check |

Important principle:

```text
Parameters should not be repeatedly tuned on the full sample until the result looks best,
because that would create overfitting.
```

## 11. Backtest Metrics

A formal study should evaluate at least the following metrics:

| Metric | Purpose |
|---|---|
| Total Return | Overall return |
| Annualized Return | Annualized performance |
| Annualized Volatility | Annualized risk |
| Sharpe Ratio | Risk-adjusted return |
| Max Drawdown | Worst peak-to-trough loss |
| Calmar Ratio | Return relative to drawdown |
| Win Rate | Percentage of profitable trades |
| Average Trade Return | Average return per trade |
| Average Holding Days | Average holding period |
| Turnover | Trading frequency |
| Transaction Cost Impact | Cost drag |
| Beta to QQQ | Exposure to the technology market |
| Alpha vs QQQ | Excess return after controlling for market beta |

Because the strategy trades technology stocks, `Beta to QQQ` and `Alpha vs QQQ` are especially important. Otherwise, the strategy may simply be capturing technology beta rather than producing stable alpha.

## 12. Ablation Study

To determine whether each layer adds value, future research should run ablation tests.

| Version | Purpose |
|---|---|
| Buy & Hold | Basic benchmark |
| Equal-weight technology portfolio | Universe benchmark |
| Stock selection only, no timing | Test the selection layer |
| Trend timing only, no selection | Test the timing layer |
| Stock selection + timing | Test the core combination |
| Stock selection + timing + macro filter | Full framework |

The ablation study should answer:

```text
Does the return come from stock selection, timing, macro filtering, or simply technology beta?
```

## 13. One-Month Sample Backtest

Sample window:

```text
2026-05-26 to 2026-06-26
```

Test symbols:

```text
MSFT, NVDA, AMAT
```

Conservative position-sizing result:

| Metric | Result |
|---|---:|
| Strategy net return | +1.49% |
| Strategy gross return | +1.53% |
| Annualized volatility | 4.93% |
| Sharpe Ratio | 3.31 |
| Max drawdown | -0.49% |
| Beta to QQQ | 0.03 |
| QQQ buy-and-hold | -2.49% |
| Equal-weight buy-and-hold | +4.02% |
| Average gross exposure | 2.61% |

Main execution points:

| Execution Date | Symbol | Action |
|---|---|---|
| 2026-05-29 | MSFT | Buy to 20% |
| 2026-06-01 | MSFT | Exit |
| 2026-06-02 | NVDA | Buy to 20% |
| 2026-06-04 | NVDA | Exit |

As of the close on 2026-06-26, the strategy holds cash.

## 14. Interpretation

In the one-month sample, the conservative version generated a net return of +1.49%, outperforming QQQ at -2.49% but underperforming the equal-weight three-stock buy-and-hold portfolio at +4.02%.

This result should not be interpreted as proof that the strategy is long-term effective. The sample is only one month, the universe contains only three stocks, and the financial, earnings, and news scores are still based mainly on manual research judgment rather than fully systematic point-in-time data.

A more appropriate interpretation is:

```text
The current backtest proves that the research workflow can run end to end,
including stock screening, macro filtering, trend-breakout signals, next-open execution,
transaction costs, position records, and benchmark comparison.
The sample result shows that conservative position sizing reduced drawdown and QQQ beta,
but stable alpha still needs to be tested with a longer period, a larger universe,
and out-of-sample validation.
```

## 15. Risks and Limitations

| Risk | Explanation |
|---|---|
| Short sample | A one-month result cannot represent long-term effectiveness |
| Small universe | Three stocks are highly sensitive to single-name effects |
| Manual score bias | Financial, earnings, and news data should be replaced by point-in-time data |
| Technology beta exposure | The strategy may simply capture the technology market trend |
| Parameter overfitting | Breakout window, moving averages, and stop thresholds need sensitivity analysis |
| Transaction costs and slippage | Current cost assumptions should be stress-tested |
| Event risk | Earnings, regulation, and supply-chain events can cause gaps |
| Capacity and liquidity | Large-cap tech stocks are liquid, but market impact still needs consideration |

## 16. Future Improvements

Future work should not only expand the universe, but also test whether the framework has stable research value.

- Expand the universe from `MSFT`, `NVDA`, and `AMAT` to 20-50 highly liquid US technology stocks.
- Extend the backtest from one month to at least five years, covering bull markets, bear markets, and high-volatility regimes.
- Replace manual research scores with point-in-time financial, earnings expectation, and news data.
- Run out-of-sample tests to avoid overfitting on the full sample.
- Conduct parameter sensitivity analysis, including breakout windows, moving-average periods, trailing stops, and VIX thresholds.
- Add stricter position sizing and single-name risk limits.
- Decompose return sources into selection contribution, timing contribution, macro-filter contribution, and technology beta.
- Compare against QQQ, XLK, SMH, and equal-weight technology portfolios.
- Produce a full research report explaining the logic, results, risks, limitations, and whether the strategy is worth further study.

## 17. Work I Would Continue During an Internship

If I had the opportunity to continue this project, I would focus on the following tasks:

- Expand the current three-stock sample to 20-50 highly liquid technology stocks.
- Replace manual research scores with quantifiable factors.
- Build a point-in-time data processing pipeline to reduce look-ahead bias.
- Extend the backtest period to more than five years.
- Run in-sample and out-of-sample tests.
- Conduct parameter sensitivity analysis.
- Decompose the sources of strategy return.
- Add stricter position sizing and risk controls.
- Produce a research report explaining whether the strategy is worth further research.

The key message is not that I have already built a profitable strategy. The key message is:

```text
The current version proves that the research workflow can run end to end.
The next stage is to make it more data-driven, out-of-sample validated,
and risk-controlled as a systematic research project.
```
