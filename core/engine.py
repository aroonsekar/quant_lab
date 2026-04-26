"""
core/engine.py
All backtesting, optimization, and walk-forward analysis logic.
"""

import vectorbt as vbt
import pandas as pd
import numpy as np
from itertools import product
from typing import Optional
from models.strategy import StrategySchema


# ---------------------------------------------------------------------------
# Signal Generation Helpers
# ---------------------------------------------------------------------------

def _generate_signals(close: pd.Series, params) -> tuple[pd.Series, pd.Series]:
    """
    Takes a strategy params object and a price Series.
    Returns (entries, exits) boolean pd.Series.
    """
    indicator_type = params.indicator
    entries = pd.Series(False, index=close.index)
    exits = pd.Series(False, index=close.index)

    if indicator_type == "RSI":
        rsi = vbt.RSI.run(close, window=params.period)
        entries = rsi.rsi_crossed_below(params.buy_threshold)
        exits = rsi.rsi_crossed_above(params.sell_threshold)

    elif indicator_type == "SMA_CROSSOVER":
        fast_ma = vbt.MA.run(close, window=params.fast_window)
        slow_ma = vbt.MA.run(close, window=params.slow_window)
        entries = fast_ma.ma_crossed_above(slow_ma)
        exits = fast_ma.ma_crossed_below(slow_ma)

    elif indicator_type == "BOLLINGER_BANDS":
        bb = vbt.BBANDS.run(close, window=params.period, alpha=params.std_dev)
        entries = close.vbt.crossed_below(bb.lower)
        exits = close.vbt.crossed_above(bb.upper)

    elif indicator_type == "MACD":
        macd = vbt.MACD.run(
            close,
            fast_window=params.fast_period,
            slow_window=params.slow_period,
            signal_window=params.signal_period,
        )
        # Bullish crossover signal
        raw_entries = macd.macd_crossed_above(macd.signal)
        raw_exits   = macd.macd_crossed_below(macd.signal)

        # 200-day MA trend filter (document recommendation):
        # Only take longs when price is above the 200-day MA — avoids fighting the macro trend.
        # Falls back gracefully if fewer than 200 bars of data are available.
        trend_window = getattr(params, "trend_filter_window", 200)
        if trend_window and len(close) > trend_window:
            trend_ma = vbt.MA.run(close, window=trend_window).ma
            above_trend = close > trend_ma
            entries = raw_entries & above_trend
        else:
            entries = raw_entries
        exits = raw_exits

    elif indicator_type == "ATR_TRAILING":
        # Trend: price above its MA = bullish bias
        ma = vbt.MA.run(close, window=params.ma_window)
        entries = close.vbt.crossed_above(ma.ma)
        exits = close.vbt.crossed_below(ma.ma)

    else:
        raise ValueError(f"Unsupported indicator: {indicator_type}")

    return entries, exits


def _build_portfolio(
    close,
    entries,
    exits,
    tp_pct,
    sl_pct,
    init_cash: float = 10_000.0,
    fees_pct: float = 0.001,
    slippage_pct: float = 0.0005,
):
    """
    Builds a VectorBT portfolio from signals and risk parameters.
    fees_pct     : commission per trade (default 0.1% each side — realistic retail broker)
    slippage_pct : price slippage per fill (default 0.05% — accounts for gap risk)
    """
    return vbt.Portfolio.from_signals(
        close=close,
        entries=entries,
        exits=exits,
        init_cash=init_cash,
        size=1.0,
        size_type="percent",
        tp_stop=tp_pct / 100.0 if tp_pct else None,
        sl_stop=sl_pct / 100.0 if sl_pct else None,
        fees=fees_pct,
        slippage=slippage_pct,
        freq="1D",
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_backtest(
    schema: StrategySchema,
    price_data: pd.DataFrame,
    fees_pct: float = 0.001,
    slippage_pct: float = 0.0005,
) -> vbt.Portfolio:
    """
    Translates the validated strategy schema into VectorBT signals and runs a backtest.

    Args:
        schema       : validated StrategySchema
        price_data   : OHLCV DataFrame from yfinance
        fees_pct     : commission rate per trade (default 0.1% — realistic retail)
        slippage_pct : slippage per fill (default 0.05% — covers gap risk on volatile stocks)

    Returns:
        vbt.Portfolio object
    """
    close = price_data["Close"]
    entries, exits = _generate_signals(close, schema.strategy_params)
    return _build_portfolio(
        close, entries, exits,
        schema.take_profit_pct, schema.stop_loss_pct,
        fees_pct=fees_pct,
        slippage_pct=slippage_pct,
    )


def run_screener(
    tickers: list[str],
    schema: StrategySchema,
    price_data_map: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    """
    Runs the strategy from `schema` across multiple tickers.
    Returns a summary DataFrame ranked by Total Return descending.
    """
    rows = []
    for ticker in tickers:
        ticker = ticker.strip().upper()
        if ticker not in price_data_map or price_data_map[ticker] is None:
            rows.append({"Ticker": ticker, "Total Return (%)": None, "Error": "No data"})
            continue
        try:
            schema_copy = schema.model_copy(update={"ticker": ticker})
            portfolio = run_backtest(schema_copy, price_data_map[ticker])
            total_ret = float(portfolio.total_return()) * 100
            trade_count = int(portfolio.trades.count())
            win_rate = float(portfolio.trades.win_rate()) * 100 if trade_count > 0 else 0.0
            max_dd = float(portfolio.max_drawdown()) * 100
            rows.append({
                "Ticker": ticker,
                "Total Return (%)": round(total_ret, 2),
                "Win Rate (%)": round(win_rate, 2),
                "Max Drawdown (%)": round(max_dd, 2),
                "Total Trades": trade_count,
                "Error": None,
            })
        except Exception as e:
            rows.append({"Ticker": ticker, "Total Return (%)": None, "Error": str(e)})

    df = pd.DataFrame(rows)
    valid = df[df["Error"].isna()].copy()
    invalid = df[df["Error"].notna()].copy()
    valid = valid.sort_values("Total Return (%)", ascending=False)
    return pd.concat([valid, invalid]).reset_index(drop=True)


def optimize_strategy(
    schema: StrategySchema,
    price_data: pd.DataFrame,
    param_grid: dict[str, list],
) -> pd.DataFrame:
    """
    Grid-search over the `param_grid` dictionary.
    Keys are attribute names on `schema.strategy_params`, values are lists of candidate values.

    Returns a DataFrame of all combinations sorted by Total Return descending.
    """
    close = price_data["Close"]
    keys = list(param_grid.keys())
    combos = list(product(*[param_grid[k] for k in keys]))

    rows = []
    base_params_dict = schema.strategy_params.model_dump()
    ParamsClass = type(schema.strategy_params)

    for combo in combos:
        combo_dict = dict(zip(keys, combo))
        try:
            new_params_dict = {**base_params_dict, **combo_dict}
            new_params = ParamsClass(**new_params_dict)
            entries, exits = _generate_signals(close, new_params)
            portfolio = _build_portfolio(
                close, entries, exits,
                schema.take_profit_pct, schema.stop_loss_pct
            )
            total_ret = float(portfolio.total_return()) * 100
            trades = int(portfolio.trades.count())
            win_rate = float(portfolio.trades.win_rate()) * 100 if trades > 0 else 0.0
            max_dd = float(portfolio.max_drawdown()) * 100
            row = {**combo_dict, "Return (%)": round(total_ret, 2), "Trades": trades,
                   "Win Rate (%)": round(win_rate, 2), "Max DD (%)": round(max_dd, 2)}
            rows.append(row)
        except Exception:
            continue

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows).sort_values("Return (%)", ascending=False).reset_index(drop=True)
    return df


def walk_forward_backtest(
    schema: StrategySchema,
    price_data: pd.DataFrame,
    n_splits: int = 5,
    train_pct: float = 0.7,
) -> tuple[list[dict], list[pd.Series]]:
    """
    Performs a walk-forward analysis:
    - Splits data into `n_splits` sequential folds
    - Trains strategy on first `train_pct` of each fold
    - Tests on remaining `(1-train_pct)` fraction
    
    Returns:
      - fold_metrics: list of dicts (one dict per fold with train/test Returns)
      - equity_curves: list of pd.Series (test equity curve per fold)
    """
    close = price_data["Close"]
    fold_size = len(close) // n_splits
    fold_metrics = []
    equity_curves = []

    for i in range(n_splits):
        start = i * fold_size
        end = start + fold_size if i < n_splits - 1 else len(close)

        fold_close = close.iloc[start:end]
        split = int(len(fold_close) * train_pct)

        train_close = fold_close.iloc[:split]
        test_close = fold_close.iloc[split:]

        if len(test_close) < 5:
            continue

        try:
            train_entries, train_exits = _generate_signals(train_close, schema.strategy_params)
            train_pf = _build_portfolio(train_close, train_entries, train_exits,
                                        schema.take_profit_pct, schema.stop_loss_pct)

            test_entries, test_exits = _generate_signals(test_close, schema.strategy_params)
            test_pf = _build_portfolio(test_close, test_entries, test_exits,
                                       schema.take_profit_pct, schema.stop_loss_pct)

            fold_metrics.append({
                "Fold": i + 1,
                "Train Period": f"{train_close.index[0].date()} → {train_close.index[-1].date()}",
                "Test Period":  f"{test_close.index[0].date()} → {test_close.index[-1].date()}",
                "Train Return (%)": round(float(train_pf.total_return()) * 100, 2),
                "Test Return (%)": round(float(test_pf.total_return()) * 100, 2),
                "Test Trades":  int(test_pf.trades.count()),
                "Test Win Rate (%)": round(float(test_pf.trades.win_rate()) * 100, 2)
                                     if test_pf.trades.count() > 0 else 0.0,
                # Low-N flag: < 3 trades in a fold is statistically unreliable (per Nvidia doc)
                "Low Trade Warning": int(test_pf.trades.count()) < 3,
            })

            equity_curves.append(test_pf.value())
        except Exception:
            continue

    return fold_metrics, equity_curves