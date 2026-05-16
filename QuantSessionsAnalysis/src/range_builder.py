"""Build OHLC price ranges for each session/day."""

from dataclasses import dataclass

import pandas as pd

from .session_slicer import get_session_ranges, slice_candles


@dataclass
class SessionRange:
    date: str                       # Trading day (YYYY-MM-DD)
    session: str                    # "london", "asia", etc.
    range_high: float               # Highest high in range period
    range_low: float                # Lowest low in range period
    high_candle_open: float         # Open of the candle that made the high
    high_candle_close: float        # Close of the candle that made the high
    low_candle_open: float          # Open of the candle that made the low
    low_candle_close: float         # Close of the candle that made the low
    range_start_time: pd.Timestamp
    range_end_time: pd.Timestamp
    session_end_time: pd.Timestamp
    num_candles: int                # Number of candles in the range
    range_size_pips: float          # (high - low) * pip_multiplier


def build_ranges(
    df: pd.DataFrame,
    config: dict,
    asset: str | None = None,
    min_candles: int = 3,
) -> list[SessionRange]:
    """Build ranges for all sessions/days in the data.

    Parameters
    ----------
    df : DataFrame with OHLC data indexed by UTC datetime.
    config : Configuration dict from settings.yaml.
    asset : Asset name (e.g. 'EURUSD') for pip calculation.
             If None, raw price difference is used (pip_multiplier=1).
    min_candles : Skip ranges with fewer candles than this.

    Returns
    -------
    List of SessionRange objects.
    """
    pip_mult = 1.0
    if asset and asset in config.get("assets", {}):
        pip_mult = config["assets"][asset]["pip_multiplier"]

    session_table = get_session_ranges(df, config)
    ranges: list[SessionRange] = []

    for _, row in session_table.iterrows():
        candles = slice_candles(df, row["range_start"], row["range_end"])

        if len(candles) < min_candles:
            continue

        # Find candle with highest high (first occurrence on tie)
        idx_high = candles["high"].idxmax()
        # Find candle with lowest low (first occurrence on tie)
        idx_low = candles["low"].idxmin()

        range_high = candles.loc[idx_high, "high"]
        range_low = candles.loc[idx_low, "low"]

        sr = SessionRange(
            date=row["date"],
            session=row["session"],
            range_high=range_high,
            range_low=range_low,
            high_candle_open=candles.loc[idx_high, "open"],
            high_candle_close=candles.loc[idx_high, "close"],
            low_candle_open=candles.loc[idx_low, "open"],
            low_candle_close=candles.loc[idx_low, "close"],
            range_start_time=row["range_start"],
            range_end_time=row["range_end"],
            session_end_time=row["session_end"],
            num_candles=len(candles),
            range_size_pips=round((range_high - range_low) * pip_mult, 2),
        )
        ranges.append(sr)

    return ranges
