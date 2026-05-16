"""Download XAUUSD 1-min candles from Dukascopy and aggregate to 5-min."""

import csv
import itertools
import json
import os
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone

BASE_URL = "https://jetta.dukascopy.com/v1/candles/minute/XAU-USD/BID"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
CHECKPOINT = os.path.join(DATA_DIR, "_dukascopy_XAUUSD_checkpoint.csv")
OUTPUT = os.path.join(DATA_DIR, "DUKASCOPY_XAUUSD_M5.csv")

START_DATE = date(2003, 5, 1)
END_DATE = date(2026, 2, 6)


def fetch_day(d: date, retries: int = 5) -> list[dict] | None:
    """Fetch 1-min candles for a single day. Returns list of {time, o, h, l, c}."""
    url = f"{BASE_URL}/{d.year}/{d.month}/{d.day}"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            time.sleep(2 ** attempt)
            continue
        except Exception:
            time.sleep(2 ** attempt)
            continue

        if not data.get("times"):
            return []

        ts_base = data["timestamp"]  # ms
        shift = data["shift"]        # ms per unit (60000 = 1 min)
        mult = data["multiplier"]
        base_o = data["open"]
        base_h = data["high"]
        base_l = data["low"]
        base_c = data["close"]

        cum_times = list(itertools.accumulate(data["times"]))
        candles = []
        for i in range(len(cum_times)):
            t_unix = int((ts_base + cum_times[i] * shift) / 1000)
            candles.append({
                "time": t_unix,
                "open":  round(base_o + data["opens"][i]  * mult, 5),
                "high":  round(base_h + data["highs"][i]  * mult, 5),
                "low":   round(base_l + data["lows"][i]   * mult, 5),
                "close": round(base_c + data["closes"][i] * mult, 5),
            })
        return candles
    return None  # all retries exhausted


def aggregate_m5(candles_1m: list[dict]) -> list[dict]:
    """Aggregate 1-min candles to 5-min OHLC."""
    if not candles_1m:
        return []
    # Group by 5-min bucket (floor to nearest 300s)
    buckets: dict[int, list[dict]] = {}
    for c in candles_1m:
        bucket = (c["time"] // 300) * 300
        buckets.setdefault(bucket, []).append(c)

    m5 = []
    for t in sorted(buckets):
        grp = buckets[t]
        m5.append({
            "time": t,
            "open":  grp[0]["open"],
            "high":  max(c["high"] for c in grp),
            "low":   min(c["low"] for c in grp),
            "close": grp[-1]["close"],
        })
    return m5


def load_checkpoint() -> set[str]:
    """Load already-downloaded dates from checkpoint."""
    done = set()
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT, "r") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            for row in reader:
                if row:
                    done.add(row[0])  # date string
    return done


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    done_dates = load_checkpoint()
    print(f"Checkpoint: {len(done_dates)} dates already downloaded")

    # Collect all M5 candles (from checkpoint + new)
    all_m5: list[dict] = []

    # Load existing checkpoint M5 data
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                all_m5.append({
                    "time": int(row["time"]),
                    "open": float(row["open"]),
                    "high": float(row["high"]),
                    "low": float(row["low"]),
                    "close": float(row["close"]),
                    "date": row["date"],
                })

    # Generate all dates to download
    current = START_DATE
    dates_to_fetch = []
    while current <= END_DATE:
        ds = current.isoformat()
        if ds not in done_dates and current.weekday() < 6:  # skip Sunday (6)
            dates_to_fetch.append(current)
        current += timedelta(days=1)

    total = len(dates_to_fetch)
    print(f"Dates to fetch: {total}")
    if total == 0:
        print("Nothing to download — writing final CSV")
        write_final(all_m5)
        return

    # Open checkpoint for appending
    ckpt_exists = os.path.exists(CHECKPOINT) and os.path.getsize(CHECKPOINT) > 0
    ckpt_f = open(CHECKPOINT, "a", newline="")
    writer = csv.writer(ckpt_f)
    if not ckpt_exists:
        writer.writerow(["date", "time", "open", "high", "low", "close"])

    failed = 0
    for idx, d in enumerate(dates_to_fetch):
        candles_1m = fetch_day(d)
        if candles_1m is None:
            failed += 1
            print(f"  [{idx+1}/{total}] {d} FAILED (retries exhausted)")
            continue

        m5 = aggregate_m5(candles_1m)
        ds = d.isoformat()
        for c in m5:
            writer.writerow([ds, c["time"], c["open"], c["high"], c["low"], c["close"]])
            all_m5.append({**c, "date": ds})

        if (idx + 1) % 50 == 0 or idx == total - 1:
            ckpt_f.flush()
            print(f"  [{idx+1}/{total}] {d} | {len(m5):>3} M5 candles | "
                  f"total={len(all_m5):,} | failed={failed}")

        # Small delay to avoid hammering the API
        time.sleep(0.15)

    ckpt_f.close()
    print(f"\nDownload complete. Failed days: {failed}")

    write_final(all_m5)


def write_final(all_m5: list[dict]):
    """Sort and write the final DUKASCOPY_XAUUSD_M5.csv."""
    all_m5.sort(key=lambda c: c["time"])

    # Deduplicate by time
    seen = set()
    unique = []
    for c in all_m5:
        if c["time"] not in seen:
            seen.add(c["time"])
            unique.append(c)

    with open(OUTPUT, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["time", "open", "high", "low", "close"])
        for c in unique:
            writer.writerow([c["time"], c["open"], c["high"], c["low"], c["close"]])

    print(f"Wrote {OUTPUT}: {len(unique):,} candles")
    if unique:
        dt0 = datetime.fromtimestamp(unique[0]["time"], tz=timezone.utc)
        dt1 = datetime.fromtimestamp(unique[-1]["time"], tz=timezone.utc)
        print(f"  Range: {dt0} -> {dt1}")


if __name__ == "__main__":
    main()
