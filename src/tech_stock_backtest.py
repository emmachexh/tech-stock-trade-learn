import argparse
import datetime as dt
import json
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd


DEFAULT_SYMBOLS = ["MSFT", "NVDA", "AMAT"]
MARKET_SYMBOL = "QQQ"
VOLATILITY_SYMBOL = "^VIX"

LOOKBACK_DUAL = 5
K1 = 0.5
K2 = 0.5
VOLUME_LOOKBACK = 20
MAX_POSITIONS = 3
COST_BPS = 5

RESEARCH_SCORES = {
    "MSFT": {"financial": 0.90, "earnings": 0.85, "news": 0.80},
    "NVDA": {"financial": 0.88, "earnings": 0.92, "news": 0.85},
    "AMAT": {"financial": 0.82, "earnings": 0.80, "news": 0.78},
}


def fetch_yahoo_daily(symbol, start, end):
    period1 = int(start.timestamp())
    period2 = int(end.timestamp())
    safe_symbol = urllib.parse.quote(symbol)

    url = (
        f"https://query2.finance.yahoo.com/v8/finance/chart/{safe_symbol}"
        f"?period1={period1}&period2={period2}"
        f"&interval=1d&events=history&includeAdjustedClose=true"
    )

    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    with urllib.request.urlopen(request, timeout=30) as response:
        raw = json.loads(response.read().decode("utf-8"))

    result = raw["chart"]["result"][0]
    timestamps = pd.to_datetime(result["timestamp"], unit="s")
    dates = timestamps.tz_localize("UTC").tz_convert("America/New_York").date

    quote = result["indicators"]["quote"][0]
    adj_close = result["indicators"]["adjclose"][0]["adjclose"]

    df = pd.DataFrame(
        {
            "open": quote["open"],
            "high": quote["high"],
            "low": quote["low"],
            "close": quote["close"],
            "volume": quote["volume"],
            "adjclose": adj_close,
        },
        index=pd.to_datetime(dates),
    ).dropna()

    adjustment = df["adjclose"] / df["close"]

    for col in ["open", "high", "low", "close"]:
        df[f"adj_{col}"] = df[col] * adjustment

    return df


def build_macro_filter(data, index):
    market = data[MARKET_SYMBOL]
    volatility = data[VOLATILITY_SYMBOL]

    macro = pd.DataFrame(index=index)
    macro["qqq_ma200"] = market["adj_close"].rolling(200).mean()
    macro["qqq_mom20"] = market["adj_close"].pct_change(20)
    macro["vix"] = volatility["adj_close"]

    risk_on = (
        (market["adj_close"] > macro["qqq_ma200"])
        & (macro["qqq_mom20"] > -0.05)
        & (macro["vix"] < 30)
    )

    macro["gross_exposure"] = np.where(
        market["adj_close"] > macro["qqq_ma200"],
        np.where(risk_on, 1.0, 0.5),
        0.0,
    )

    return macro


def calculate_research_score(symbol, macro_score, price_score):
    scores = RESEARCH_SCORES.get(
        symbol,
        {"financial": 0.75, "earnings": 0.75, "news": 0.75},
    )

    return (
        scores["financial"] * 0.30
        + scores["earnings"] * 0.25
        + macro_score * 0.20
        + price_score * 0.15
        + scores["news"] * 0.10
    )


def build_signals(data, index, universe, macro):
    raw_holding = pd.DataFrame(0.0, index=index, columns=universe)
    final_score = pd.DataFrame(np.nan, index=index, columns=universe)
    signal_log = []

    for symbol in universe:
        df = data[symbol]

        hh = df["adj_high"].shift(1).rolling(LOOKBACK_DUAL).max()
        ll = df["adj_low"].shift(1).rolling(LOOKBACK_DUAL).min()
        hc = df["adj_close"].shift(1).rolling(LOOKBACK_DUAL).max()
        lc = df["adj_close"].shift(1).rolling(LOOKBACK_DUAL).min()

        trading_range = pd.concat([hh - lc, hc - ll], axis=1).max(axis=1)

        buy_line = df["adj_open"] + K1 * trading_range
        sell_line = df["adj_open"] - K2 * trading_range

        ma20 = df["adj_close"].rolling(20).mean()
        ma50 = df["adj_close"].rolling(50).mean()
        vol20 = df["volume"].rolling(VOLUME_LOOKBACK).mean()

        momentum20 = df["adj_close"].pct_change(20)
        momentum60 = df["adj_close"].pct_change(60)

        price_score = (
            0.55 * momentum20
            + 0.35 * momentum60
            + 0.10 * (df["volume"] / vol20 - 1.0)
        ).clip(-1, 1)

        for date in index:
            macro_score = macro.at[date, "gross_exposure"]
            ps = price_score.at[date]

            if pd.notna(ps):
                final_score.at[date, symbol] = calculate_research_score(
                    symbol=symbol,
                    macro_score=macro_score,
                    price_score=float((ps + 1) / 2),
                )

        entry_signal = (
            (df["adj_high"] > buy_line)
            & (df["adj_close"] > ma50)
            & (df["volume"] > 0.8 * vol20)
        )

        exit_signal = (df["adj_low"] < sell_line) | (df["adj_close"] < ma20)

        holding = False
        peak_price = np.nan

        for date in index:
            close_price = df.at[date, "adj_close"]
            exited_today = False

            if holding:
                peak_price = max(peak_price, close_price)
                trailing_stop = close_price < 0.90 * peak_price

                if bool(exit_signal.at[date]) or trailing_stop:
                    holding = False
                    peak_price = np.nan
                    exited_today = True
                    signal_log.append(
                        {
                            "signal_date": str(date.date()),
                            "symbol": symbol,
                            "action": "EXIT_NEXT_OPEN",
                        }
                    )

            if (not holding) and (not exited_today) and bool(entry_signal.at[date]):
                holding = True
                peak_price = close_price
                signal_log.append(
                    {
                        "signal_date": str(date.date()),
                        "symbol": symbol,
                        "action": "ENTRY_NEXT_OPEN",
                    }
                )

            raw_holding.at[date, symbol] = 1.0 if holding else 0.0

    return raw_holding, final_score, signal_log


def build_target_weights(raw_holding, final_score, macro, index, universe):
    target = pd.DataFrame(0.0, index=index, columns=universe)

    for date in index:
        active = [symbol for symbol in universe if raw_holding.at[date, symbol] > 0]

        if not active:
            continue

        ranked = sorted(
            active,
            key=lambda symbol: final_score.at[date, symbol]
            if pd.notna(final_score.at[date, symbol])
            else -999,
            reverse=True,
        )

        selected = ranked[:MAX_POSITIONS]
        gross = macro.at[date, "gross_exposure"]

        if gross <= 0:
            continue

        weight = gross / len(selected)

        for symbol in selected:
            target.at[date, symbol] = weight

    return target


def run_backtest(data, index, universe, target_close):
    weights = target_close.shift(1).fillna(0.0)

    open_prices = pd.DataFrame(
        {symbol: data[symbol]["adj_open"] for symbol in universe}
    )

    open_to_open_returns = open_prices.pct_change().fillna(0.0)

    turnover = weights.diff().abs().sum(axis=1).fillna(weights.abs().sum(axis=1))
    gross_return = (weights * open_to_open_returns).sum(axis=1)
    net_return = gross_return - turnover * (COST_BPS / 10000.0)

    backtest = pd.DataFrame(
        {
            "gross_return": gross_return,
            "net_return": net_return,
            "turnover": turnover,
            "gross_exposure": weights.abs().sum(axis=1),
        },
        index=index,
    )

    return backtest, weights


def total_return(series):
    return float((1 + series.fillna(0.0)).prod() - 1)


def max_drawdown(series):
    curve = (1 + series.fillna(0.0)).cumprod()
    return float((curve / curve.cummax() - 1).min())


def summarize(backtest, data, index, universe, weights, signal_log, months):
    latest_date = index.max()
    start_cutoff = latest_date - pd.DateOffset(months=months)
    test_start = index[index >= start_cutoff][0]

    mask = (index >= test_start) & (index <= latest_date)
    result = backtest.loc[mask]

    benchmark = {}

    for symbol in universe + [MARKET_SYMBOL]:
        px = data[symbol]["adj_open"].loc[mask]
        benchmark[symbol] = float(px.iloc[-1] / px.iloc[0] - 1)

    equal_weight_returns = pd.DataFrame(
        {symbol: data[symbol]["adj_open"] for symbol in universe}
    ).pct_change().loc[mask]

    benchmark["equal_weight_universe"] = float(
        (1 + equal_weight_returns.mean(axis=1).fillna(0.0)).cumprod().iloc[-1] - 1
    )

    trades = weights.loc[mask].diff().fillna(weights.loc[mask]).stack()
    trades = trades[trades.abs() > 1e-9]

    trade_log = []

    for (date, symbol), change in trades.items():
        trade_log.append(
            {
                "execution_date_open": str(date.date()),
                "symbol": symbol,
                "change_weight": round(float(change), 4),
                "new_weight": round(float(weights.at[date, symbol]), 4),
            }
        )

    recent_signal_log = [
        item
        for item in signal_log
        if pd.Timestamp(item["signal_date"]) >= test_start - pd.Timedelta(days=7)
    ]

    return {
        "period": [str(test_start.date()), str(latest_date.date())],
        "trading_days": int(mask.sum()),
        "strategy": {
            "net_return": total_return(result["net_return"]),
            "gross_return": total_return(result["gross_return"]),
            "max_drawdown": max_drawdown(result["net_return"]),
            "average_gross_exposure": float(result["gross_exposure"].mean()),
            "turnover_sum": float(result["turnover"].sum()),
            "active_days": int((result["gross_exposure"] > 0).sum()),
        },
        "benchmark": benchmark,
        "latest_weights": {
            symbol: round(float(value), 4)
            for symbol, value in weights.loc[latest_date].to_dict().items()
        },
        "trade_log": trade_log,
        "signal_log_near_window": recent_signal_log,
    }


def parse_args():
    parser = argparse.ArgumentParser(
        description="Backtest a multi-dimensional US tech stock strategy."
    )
    parser.add_argument(
        "--symbols",
        nargs="+",
        default=DEFAULT_SYMBOLS,
        help="Stock symbols to test. Default: MSFT NVDA AMAT",
    )
    parser.add_argument(
        "--months",
        type=int,
        default=1,
        help="Backtest result window in months. Default: 1",
    )
    parser.add_argument(
        "--data-start",
        default="2025-01-01",
        help="Data start date used for indicators. Default: 2025-01-01",
    )
    parser.add_argument(
        "--data-end",
        default=None,
        help="Data end date. Default: tomorrow in UTC",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    universe = args.symbols

    data_start = dt.datetime.fromisoformat(args.data_start).replace(
        tzinfo=dt.timezone.utc
    )

    if args.data_end:
        data_end = dt.datetime.fromisoformat(args.data_end).replace(
            tzinfo=dt.timezone.utc
        )
    else:
        data_end = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)

    all_symbols = list(dict.fromkeys(universe + [MARKET_SYMBOL, VOLATILITY_SYMBOL]))
    data = {
        symbol: fetch_yahoo_daily(symbol, data_start, data_end)
        for symbol in all_symbols
    }

    index = data[MARKET_SYMBOL].index

    for symbol in all_symbols:
        index = index.intersection(data[symbol].index)

    index = index.sort_values()

    for symbol in all_symbols:
        data[symbol] = data[symbol].loc[index].copy()

    macro = build_macro_filter(data, index)
    raw_holding, final_score, signal_log = build_signals(data, index, universe, macro)
    target_close = build_target_weights(raw_holding, final_score, macro, index, universe)
    backtest, weights = run_backtest(data, index, universe, target_close)
    summary = summarize(
        backtest=backtest,
        data=data,
        index=index,
        universe=universe,
        weights=weights,
        signal_log=signal_log,
        months=args.months,
    )

    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

