"""Segment candle data by trading session and day."""

from datetime import time, timedelta

import pandas as pd


def _parse_time(time_str: str) -> time:
    """Parse 'HH:MM' string to datetime.time."""
    parts = time_str.split(":")
    return time(int(parts[0]), int(parts[1]))


def get_session_ranges(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Build a table of session ranges for every trading day in the data.

    For each calendar date and each session, computes:
      - range_start: session open + offset
      - range_end:   range_start + duration
      - session_end: open of the next session

    Sydney (22:00 UTC) crosses midnight.  Its trading day is assigned
    to the *next* calendar day (e.g. Sydney opening Monday 22:00 →
    trading_day = Tuesday).

    Returns DataFrame with columns:
        date, session, range_start, range_end, session_end
    """
    sessions_cfg = config["sessions"]
    duration = timedelta(minutes=config["range"]["duration_minutes"])
    offset = timedelta(minutes=config["range"]["offset_minutes"])

    # Pre-compute session open times
    session_opens = {
        key: _parse_time(val["open_utc"]) for key, val in sessions_cfg.items()
    }

    # Get unique calendar dates present in the data
    dates = pd.Series(df.index.date).unique()

    rows = []
    for d in dates:
        d_ts = pd.Timestamp(d, tz="UTC")

        for sess_key, sess_cfg in sessions_cfg.items():
            open_t = session_opens[sess_key]
            next_sess_key = sess_cfg["next_session"]
            next_open_t = session_opens[next_sess_key]

            # Session open timestamp
            sess_open = d_ts + timedelta(hours=open_t.hour, minutes=open_t.minute)

            # Range start/end
            range_start = sess_open + offset
            range_end = range_start + duration

            # Session end = next session open
            next_open = d_ts + timedelta(hours=next_open_t.hour, minutes=next_open_t.minute)

            # If next session opens earlier in the day than this session,
            # it means the next session is on the following calendar day.
            if next_open_t <= open_t:
                next_open += timedelta(days=1)

            session_end = next_open

            # Assign trading day
            if open_t >= time(22, 0):
                # Sydney case: trading day is the next calendar day
                trading_day = (d_ts + timedelta(days=1)).strftime("%Y-%m-%d")
            else:
                trading_day = d_ts.strftime("%Y-%m-%d")

            rows.append({
                "date": trading_day,
                "session": sess_key,
                "range_start": range_start,
                "range_end": range_end,
                "session_end": session_end,
            })

    result = pd.DataFrame(rows)

    # Drop duplicates (Sydney from different calendar dates may map to same trading day)
    result = result.drop_duplicates(subset=["date", "session"], keep="first")

    # Sort by range_start
    result = result.sort_values("range_start").reset_index(drop=True)

    # Filter to only include ranges that overlap with actual data
    data_start = df.index.min()
    data_end = df.index.max()
    result = result[
        (result["range_start"] >= data_start - timedelta(hours=1))
        & (result["range_end"] <= data_end + timedelta(hours=1))
    ].reset_index(drop=True)

    return result


def slice_candles(
    df: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp
) -> pd.DataFrame:
    """Return candles where start <= timestamp < end.

    Uses searchsorted for O(log n) lookups instead of O(n) boolean masks.
    Requires the DataFrame index to be sorted (guaranteed by load_csv).
    """
    i = df.index.searchsorted(start, side="left")
    j = df.index.searchsorted(end, side="left")
    return df.iloc[i:j]
