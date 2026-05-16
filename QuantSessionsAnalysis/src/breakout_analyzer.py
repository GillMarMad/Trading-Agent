"""Detect range breakouts and measure post-breakout excursion."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .range_builder import SessionRange
from .session_slicer import slice_candles


@dataclass
class BreakoutResult:
    session_range: SessionRange

    # Breakout info
    breakout_direction: str | None      # "up", "down", or None
    breakout_time: pd.Timestamp | None
    breakout_price: float | None        # The level that was broken

    # Post-breakout movement (until next session open)
    max_favorable_excursion: float      # Max move in breakout direction (pips)
    max_adverse_excursion: float        # Max move against breakout (pips)
    close_at_session_end: float | None  # Price at session end
    net_movement_pips: float            # Net move breakout → session end (pips)
    net_movement_pct: float             # Net move as % of breakout price

    # Drawdown-to-MFE metrics
    mfe_time: pd.Timestamp | None       # When MFE was reached
    drawdown_to_mfe: float              # Max adverse excursion before MFE (pips)
    reward_risk_ratio: float            # MFE / drawdown_to_mfe

    # Metadata
    post_breakout_candles: int


def analyze_breakouts(
    df: pd.DataFrame,
    ranges: list[SessionRange],
    config: dict,
    asset: str | None = None,
) -> list[BreakoutResult]:
    """Detect breakouts and measure excursion for each SessionRange.

    For each range:
      1. Get candles from range_end to session_end.
      2. Walk forward to find the first candle that breaks range_high or range_low.
      3. If both levels break on the same candle, decide by proximity of open.
      4. Measure max favorable/adverse excursion and net movement.
    """
    pip_mult = 1.0
    if asset and asset in config.get("assets", {}):
        pip_mult = config["assets"][asset]["pip_multiplier"]

    results: list[BreakoutResult] = []

    for sr in ranges:
        post_candles = slice_candles(df, sr.range_end_time, sr.session_end_time)

        if post_candles.empty:
            results.append(_no_breakout(sr, post_candles))
            continue

        # Vectorized breakout detection — replaces iterrows loop
        closes = post_candles["close"].values
        broke_up = closes > sr.range_high
        broke_down = closes < sr.range_low
        broke_any = broke_up | broke_down

        if not broke_any.any():
            results.append(_no_breakout(sr, post_candles))
            continue

        first_pos = np.argmax(broke_any)  # first True index
        if broke_up[first_pos] and broke_down[first_pos]:
            opens = post_candles["open"].values
            if abs(opens[first_pos] - sr.range_high) <= abs(opens[first_pos] - sr.range_low):
                breakout_dir = "up"
            else:
                breakout_dir = "down"
        elif broke_up[first_pos]:
            breakout_dir = "up"
        else:
            breakout_dir = "down"

        breakout_idx = post_candles.index[first_pos]
        breakout_level = sr.range_high if breakout_dir == "up" else sr.range_low

        # Remaining candles from breakout candle to session end
        remaining = post_candles.loc[breakout_idx:]

        session_end_price = post_candles.iloc[-1]["close"]

        if breakout_dir == "up":
            mfe = (remaining["high"].max() - breakout_level) * pip_mult
            mae = (breakout_level - remaining["low"].min()) * pip_mult
            net_pips = (session_end_price - breakout_level) * pip_mult
            mfe_idx = remaining["high"].idxmax()
        else:  # down
            mfe = (breakout_level - remaining["low"].min()) * pip_mult
            mae = (remaining["high"].max() - breakout_level) * pip_mult
            net_pips = (breakout_level - session_end_price) * pip_mult
            mfe_idx = remaining["low"].idxmin()

        mfe = max(mfe, 0.0)
        mae = max(mae, 0.0)

        # Drawdown-to-MFE: max adverse excursion from breakout to the MFE candle
        sub = remaining.loc[:mfe_idx]
        if breakout_dir == "up":
            dd = (breakout_level - sub["low"].min()) * pip_mult
        else:
            dd = (sub["high"].max() - breakout_level) * pip_mult
        dd = max(dd, 0.0)

        if dd > 0:
            rr_ratio = mfe / dd
        elif mfe > 0:
            rr_ratio = mfe
        else:
            rr_ratio = 0.0

        net_pct = (net_pips / (breakout_level * pip_mult)) * 100 if breakout_level != 0 else 0.0

        results.append(BreakoutResult(
            session_range=sr,
            breakout_direction=breakout_dir,
            breakout_time=breakout_idx,
            breakout_price=breakout_level,
            max_favorable_excursion=round(mfe, 2),
            max_adverse_excursion=round(mae, 2),
            close_at_session_end=session_end_price,
            net_movement_pips=round(net_pips, 2),
            net_movement_pct=round(net_pct, 4),
            mfe_time=mfe_idx,
            drawdown_to_mfe=round(dd, 2),
            reward_risk_ratio=round(rr_ratio, 2),
            post_breakout_candles=len(remaining),
        ))

    return results


def _no_breakout(sr: SessionRange, post_candles: pd.DataFrame) -> BreakoutResult:
    """Create a BreakoutResult for a range with no breakout."""
    session_end_price = post_candles.iloc[-1]["close"] if not post_candles.empty else None
    return BreakoutResult(
        session_range=sr,
        breakout_direction=None,
        breakout_time=None,
        breakout_price=None,
        max_favorable_excursion=0.0,
        max_adverse_excursion=0.0,
        close_at_session_end=session_end_price,
        net_movement_pips=0.0,
        net_movement_pct=0.0,
        mfe_time=None,
        drawdown_to_mfe=0.0,
        reward_risk_ratio=0.0,
        post_breakout_candles=len(post_candles),
    )
