"""Download forex/commodity M1 data from Dukascopy and save as M5 CSV.

Fetches daily delta-compressed JSON from Dukascopy's public endpoint,
decodes into M1 candles, resamples to M5, and writes a single CSV
compatible with load_csv().

Usage:
    python scripts/download_dukascopy.py EUR-USD 2003-05-04
    python scripts/download_dukascopy.py XAG-USD 2003-06-02

Resumable: saves progress to a CSV checkpoint file. Re-run to continue
from where it left off.
"""

import sys
import time
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
BASE_URL = "https://jetta.dukascopy.com/v1/candles/minute"
END_DATE = date.today()
PROJECT_ROOT = Path(__file__).resolve().parent.parent
REQUEST_DELAY = 0.05  # seconds between requests


# ---------------------------------------------------------------------------
# Decode
# ---------------------------------------------------------------------------
def decode_day(data: dict) -> pd.DataFrame:
    """Decode delta-compressed Dukascopy JSON into M1 OHLC DataFrame."""
    if not data or "times" not in data or not data["times"]:
        return pd.DataFrame()

    ts_base = data["timestamp"]
    mult = data["multiplier"]
    shift = data["shift"]

    times_cs = np.cumsum(data["times"]).astype(np.int64)
    candle_ts = ts_base + times_cs * shift

    opens  = data["open"]  + np.cumsum(data["opens"])  * mult
    highs  = data["high"]  + np.cumsum(data["highs"])  * mult
    lows   = data["low"]   + np.cumsum(data["lows"])   * mult
    closes = data["close"] + np.cumsum(data["closes"]) * mult

    dt_index = pd.to_datetime(candle_ts, unit="ms", utc=True)

    return pd.DataFrame(
        {"open": opens, "high": highs, "low": lows, "close": closes},
        index=dt_index,
    )


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------
def fetch_day(session: requests.Session, base_url: str, d: date) -> pd.DataFrame:
    """Fetch and decode a single day. Returns empty DataFrame on failure."""
    url = f"{base_url}/{d.year}/{d.month}/{d.day}"
    for attempt in range(3):
        try:
            resp = session.get(url, timeout=20)
            if resp.status_code == 200:
                return decode_day(resp.json())
            return pd.DataFrame()
        except Exception:
            time.sleep(1 * (attempt + 1))
    return pd.DataFrame()


def download_all(
    symbol_url: str,
    start: date,
    end: date,
    checkpoint_path: Path,
    existing: pd.DataFrame | None = None,
):
    """Download day-by-day from start to end, skipping Saturdays."""
    if existing is not None and not existing.empty:
        last_ts = existing.index.max()
        resume_date = last_ts.date() + timedelta(days=1)
        if resume_date > start:
            print(f"Resuming from {resume_date} (checkpoint has data up to {last_ts})")
            start = resume_date

    sess = requests.Session()
    sess.headers.update({"User-Agent": "QuantSessionsAnalysis/1.0"})

    frames: list[pd.DataFrame] = []
    current = start
    total_days = (end - start).days + 1
    downloaded = 0
    empty = 0

    print(f"Downloading {total_days} days: {start} -> {end}")

    while current <= end:
        if current.weekday() == 5:  # Saturday
            current += timedelta(days=1)
            continue

        df = fetch_day(sess, symbol_url, current)
        if not df.empty:
            frames.append(df)
            downloaded += 1
        else:
            empty += 1

        day_num = (current - start).days + 1
        if day_num % 500 == 0 or current == end:
            print(f"  [{day_num}/{total_days}] downloaded={downloaded} empty={empty}",
                  flush=True)
            if frames:
                _save_checkpoint(frames, existing, checkpoint_path)

        current += timedelta(days=1)
        time.sleep(REQUEST_DELAY)

    print(f"Finished: {downloaded} days downloaded, {empty} empty/skipped", flush=True)
    return frames


def _save_checkpoint(
    new_frames: list[pd.DataFrame],
    existing: pd.DataFrame | None,
    checkpoint_path: Path,
):
    """Save accumulated data to CSV checkpoint."""
    combined = pd.concat(new_frames)
    if existing is not None and not existing.empty:
        combined = pd.concat([existing, combined])
    combined = combined.sort_index()
    combined = combined[~combined.index.duplicated(keep="first")]
    combined.to_csv(checkpoint_path)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def run(symbol: str, start_date: date):
    """Run download for a single symbol."""
    # symbol like "EUR-USD" -> file name "DUKASCOPY_EURUSD_M5.csv"
    asset_name = symbol.replace("-", "")
    symbol_url = f"{BASE_URL}/{symbol}/BID"
    output_csv = PROJECT_ROOT / "data" / f"DUKASCOPY_{asset_name}_M5.csv"
    checkpoint = PROJECT_ROOT / "data" / f"_dukascopy_{asset_name}_checkpoint.csv"

    print(f"=== {symbol} ({asset_name}) ===", flush=True)

    # Load checkpoint if exists
    existing = None
    if checkpoint.exists():
        existing = pd.read_csv(checkpoint, index_col=0, parse_dates=True)
        if existing.index.tz is None:
            existing.index = existing.index.tz_localize("UTC")
        print(f"Loaded checkpoint: {len(existing)} M1 candles "
              f"({existing.index.min()} to {existing.index.max()})")

    # Download
    new_frames = download_all(symbol_url, start_date, END_DATE, checkpoint, existing)

    # Merge
    all_frames = []
    if existing is not None and not existing.empty:
        all_frames.append(existing)
    all_frames.extend(new_frames)

    if not all_frames:
        print("No data downloaded.")
        return

    m1 = pd.concat(all_frames).sort_index()
    m1 = m1[~m1.index.duplicated(keep="first")]
    print(f"\nTotal M1 candles: {len(m1)} ({m1.index.min()} to {m1.index.max()})")

    # Save final checkpoint
    m1.to_csv(checkpoint)

    # Resample to M5
    m5 = m1.resample("5T").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}
    ).dropna()

    # Round to 5 decimal places
    for col in ["open", "high", "low", "close"]:
        m5[col] = m5[col].round(5)

    m5.index.name = "time"
    print(f"Total M5 candles: {len(m5)}")

    # Save CSV with Unix timestamps (seconds) for load_csv compatibility
    m5_out = m5.copy()
    m5_out.index = (m5_out.index.astype(np.int64) // 10**9).astype(int)
    m5_out.to_csv(output_csv)
    print(f"Saved to {output_csv} ({output_csv.stat().st_size / 1e6:.1f} MB)")


def main():
    if len(sys.argv) < 3:
        print("Usage: python download_dukascopy.py SYMBOL START_DATE")
        print("  e.g. python download_dukascopy.py EUR-USD 2003-05-04")
        sys.exit(1)

    symbol = sys.argv[1]
    start_date = date.fromisoformat(sys.argv[2])
    run(symbol, start_date)


if __name__ == "__main__":
    main()
