"""Simulate fixed TP/SL trades on range breakouts."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .breakout_analyzer import BreakoutResult
from .session_slicer import slice_candles


@dataclass
class TradeResult:
    date: str
    session: str
    direction: str  # "long" or "short"

    entry_price: float
    tp_price: float
    sl_price: float
    exit_price: float

    outcome: str  # "tp", "sl", "timeout"
    pnl_pips: float

    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    duration_candles: int
    duration_minutes: float

    range_size_pips: float
    range_high: float
    range_low: float

    breakout_candle_number: int  # candles after range_end until breakout
    candles_remaining_in_session: int
    breakout_candle_open: float  # open of the breakout candle (gap analysis)

    tp_pips: float
    sl_pips: float


def simulate_fixed_tp_sl(
    results: list[BreakoutResult],
    df: pd.DataFrame,
    tp_pips: float = 10.0,
    sl_pips: float = 10.0,
    pip_multiplier: float = 10000.0,
    session_filter: str | None = None,
) -> list[TradeResult]:
    """Simulate fixed TP/SL trades for each breakout.

    Parameters
    ----------
    results : BreakoutResult list from analyze_breakouts.
    df : Full OHLC DataFrame (for candle lookups).
    tp_pips : Take-profit distance in pips.
    sl_pips : Stop-loss distance in pips.
    pip_multiplier : Pips per price unit (10000 for GBPUSD).
    session_filter : If set, only simulate trades for this session (e.g. "asia").

    Returns
    -------
    List of TradeResult.
    """
    tp_distance = tp_pips / pip_multiplier
    sl_distance = sl_pips / pip_multiplier

    trades: list[TradeResult] = []

    for r in results:
        # Skip non-breakouts
        if r.breakout_direction is None:
            continue

        sr = r.session_range

        # Session filter
        if session_filter and sr.session != session_filter:
            continue

        # Direction
        direction = "long" if r.breakout_direction == "up" else "short"
        entry_price = r.breakout_price

        if direction == "long":
            tp_price = entry_price + tp_distance
            sl_price = entry_price - sl_distance
        else:
            tp_price = entry_price - tp_distance
            sl_price = entry_price + sl_distance

        # Get candles from breakout to session end
        post_candles = slice_candles(df, r.breakout_time, sr.session_end_time)

        if post_candles.empty:
            continue

        # Count candles from range_end to breakout for breakout_candle_number
        pre_breakout = slice_candles(df, sr.range_end_time, r.breakout_time)
        breakout_candle_number = len(pre_breakout)  # 0 = first candle after range

        # Walk candles to find TP or SL hit
        outcome = "timeout"
        exit_price = post_candles.iloc[-1]["close"]
        exit_time = post_candles.index[-1]
        exit_candle_idx = len(post_candles) - 1

        for i in range(len(post_candles)):
            candle = post_candles.iloc[i]
            high = candle["high"]
            low = candle["low"]
            candle_open = candle["open"]

            if direction == "long":
                tp_hit = high >= tp_price
                sl_hit = low <= sl_price
            else:
                tp_hit = low <= tp_price
                sl_hit = high >= sl_price

            if tp_hit and sl_hit:
                # Same-candle conflict: distance from open decides
                if direction == "long":
                    dist_to_tp = abs(candle_open - tp_price)
                    dist_to_sl = abs(candle_open - sl_price)
                else:
                    dist_to_tp = abs(candle_open - tp_price)
                    dist_to_sl = abs(candle_open - sl_price)

                if dist_to_sl <= dist_to_tp:
                    # SL closer to open → SL hit first
                    outcome = "sl"
                    exit_price = sl_price
                else:
                    outcome = "tp"
                    exit_price = tp_price
                exit_time = post_candles.index[i]
                exit_candle_idx = i
                break
            elif tp_hit:
                outcome = "tp"
                exit_price = tp_price
                exit_time = post_candles.index[i]
                exit_candle_idx = i
                break
            elif sl_hit:
                outcome = "sl"
                exit_price = sl_price
                exit_time = post_candles.index[i]
                exit_candle_idx = i
                break

        # Compute P&L
        if direction == "long":
            pnl_pips = (exit_price - entry_price) * pip_multiplier
        else:
            pnl_pips = (entry_price - exit_price) * pip_multiplier

        duration_candles = exit_candle_idx + 1
        duration_minutes = (exit_time - r.breakout_time).total_seconds() / 60.0

        candles_remaining = len(post_candles) - (exit_candle_idx + 1)

        trades.append(TradeResult(
            date=sr.date,
            session=sr.session,
            direction=direction,
            entry_price=entry_price,
            tp_price=tp_price,
            sl_price=sl_price,
            exit_price=round(exit_price, 6),
            outcome=outcome,
            pnl_pips=round(pnl_pips, 2),
            entry_time=r.breakout_time,
            exit_time=exit_time,
            duration_candles=duration_candles,
            duration_minutes=round(duration_minutes, 1),
            range_size_pips=sr.range_size_pips,
            range_high=sr.range_high,
            range_low=sr.range_low,
            breakout_candle_number=breakout_candle_number,
            candles_remaining_in_session=candles_remaining,
            breakout_candle_open=post_candles.iloc[0]["open"],
            tp_pips=tp_pips,
            sl_pips=sl_pips,
        ))

    return trades


def trades_to_dataframe(trades: list[TradeResult]) -> pd.DataFrame:
    """Flatten TradeResult list to a DataFrame with derived columns."""
    if not trades:
        return pd.DataFrame()

    rows = []
    for t in trades:
        rows.append({
            "date": t.date,
            "session": t.session,
            "direction": t.direction,
            "entry_price": t.entry_price,
            "tp_price": t.tp_price,
            "sl_price": t.sl_price,
            "exit_price": t.exit_price,
            "outcome": t.outcome,
            "pnl_pips": t.pnl_pips,
            "entry_time": t.entry_time,
            "exit_time": t.exit_time,
            "duration_candles": t.duration_candles,
            "duration_minutes": t.duration_minutes,
            "range_size_pips": t.range_size_pips,
            "range_high": t.range_high,
            "range_low": t.range_low,
            "breakout_candle_number": t.breakout_candle_number,
            "candles_remaining_in_session": t.candles_remaining_in_session,
            "breakout_candle_open": t.breakout_candle_open,
            "tp_pips": t.tp_pips,
            "sl_pips": t.sl_pips,
        })

    tdf = pd.DataFrame(rows)

    # Derived columns
    dt = pd.to_datetime(tdf["date"])
    tdf["dow"] = dt.dt.dayofweek  # 0=Mon..6=Sun
    tdf["month"] = dt.dt.month
    tdf["year"] = dt.dt.year
    tdf["won"] = tdf["outcome"] == "tp"
    tdf["hour_of_breakout"] = tdf["entry_time"].dt.hour

    return tdf
