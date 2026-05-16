"""Load and normalize CSV price data and YAML configuration."""

from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def load_csv(filepath: str, tz: str | None = None) -> pd.DataFrame:
    """Read a CSV with columns: timestamp, open, high, low, close.

    Auto-detects whether timestamp is Unix seconds, Unix milliseconds,
    or a datetime string.  Returns a DataFrame indexed by UTC datetime
    with columns: open, high, low, close.

    Parameters
    ----------
    filepath : Path to CSV file.
    tz : Timezone of the timestamps in the CSV (e.g. "Etc/GMT+2" for UTC-2,
         "US/Eastern", etc.).  If None, timestamps are assumed UTC.
         Note: in the Etc/GMT convention the sign is inverted — UTC-2 is "Etc/GMT+2".
    """
    df = pd.read_csv(filepath)

    # Normalize column names to lowercase
    df.columns = [c.strip().lower() for c in df.columns]

    # Identify the timestamp column (first column, or one named 'timestamp'/'date'/'time'/'datetime')
    ts_col = None
    for candidate in ("timestamp", "datetime", "date", "time"):
        if candidate in df.columns:
            ts_col = candidate
            break
    if ts_col is None:
        ts_col = df.columns[0]

    # Auto-detect format
    sample = df[ts_col].dropna().iloc[0]

    if isinstance(sample, (int, float, np.integer, np.floating)) or (isinstance(sample, str) and sample.replace(".", "", 1).isdigit()):
        numeric_val = float(sample)
        if numeric_val > 1_000_000_000_000:
            # Unix milliseconds
            df[ts_col] = pd.to_datetime(df[ts_col], unit="ms", utc=True)
        else:
            # Unix seconds
            df[ts_col] = pd.to_datetime(df[ts_col], unit="s", utc=True)
    else:
        # Datetime string — parse without timezone, then localize
        df[ts_col] = pd.to_datetime(df[ts_col])

    df = df.set_index(ts_col)
    df.index.name = "datetime"

    # Assign timezone and convert to UTC
    if df.index.tz is None:
        df.index = df.index.tz_localize(tz or "UTC")

    if df.index.tz is not None and str(df.index.tz) != "UTC":
        df.index = df.index.tz_convert("UTC")

    # Keep only OHLC columns
    ohlc_cols = ["open", "high", "low", "close"]
    missing = [c for c in ohlc_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df[ohlc_cols].copy()
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="first")]

    # Convert to float
    for col in ohlc_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()
    return df


def load_config(config_path: str = "config/settings.yaml") -> dict:
    """Read and return YAML configuration."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
