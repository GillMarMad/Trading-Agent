"""
Dukascopy daily candle downloader.

Usage as module:
    from dukascopy_download import DukascopyDownloader

    dl = DukascopyDownloader()
    df = dl.get_candles("EUR-USD", 2018)
    df = dl.get_candles("GBP-USD", range(2018, 2024), side="ASK")

Usage as script:
    python dukascopy_download.py --pair EUR-USD --year 2018 --side BID
"""

import argparse
import requests
import pandas as pd
from datetime import datetime, timezone
from typing import Union


class DukascopyDownloader:
    BASE_URL = "https://jetta.dukascopy.com/v1/candles/day"

    def __init__(self, timeout: int = 30):
        self._timeout = timeout
        self._session = requests.Session()

    def _fetch(self, pair: str, year: int, side: str) -> dict:
        current_year = datetime.now(timezone.utc).year
        if year == current_year:
            url = f"{self.BASE_URL}/{pair}/{side}"
        else:
            url = f"{self.BASE_URL}/{pair}/{side}/{year}"
        print(url)
        resp = self._session.get(url, timeout=self._timeout)
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def _decompress(data: dict) -> pd.DataFrame:
        mult = data["multiplier"]
        shift = data["shift"]
        base_ts = data["timestamp"]

        prev = {k: data[k] for k in ("open", "high", "low", "close")}
        arrays = {k: data[f"{k}s"] for k in ("open", "high", "low", "close")}

        times = data["times"]
        volumes = data["volumes"]

        rows = []
        cum_ts = base_ts

        for i in range(len(times)):
            cum_ts += times[i] * shift
            cur = {k: prev[k] + arrays[k][i] * mult for k in prev}

            rows.append({
                "date": datetime.fromtimestamp(cum_ts / 1000, tz=timezone.utc).date(),
                "open": round(cur["open"], 5),
                "high": round(cur["high"], 5),
                "low": round(cur["low"], 5),
                "close": round(cur["close"], 5),
                "volume": volumes[i],
            })
            prev = cur

        return pd.DataFrame(rows)

    def get_candles(
        self,
        pair: str,
        year_from: int,
        year_to: int = None,
        side: str = "BID",
    ) -> pd.DataFrame:
        """
        Download and decompress daily candles.

        Args:
            pair:      Currency pair, e.g. "EUR-USD".
            year_from: Start year (inclusive).
            year_to:   End year (inclusive). If None, downloads only year_from.
            side:      "BID" or "ASK".

        Returns:
            DataFrame with columns: date, open, high, low, close, volume.
        """
        if year_to is None:
            year_to = year_from

        frames = []
        for year in range(year_from, year_to + 1):
            data = self._fetch(pair, year, side)
            frames.append(self._decompress(data))

        df = pd.concat(frames, ignore_index=True)
        df["date"] = pd.to_datetime(df["date"])
        return df

    @staticmethod
    def resample(df: pd.DataFrame, timeframe: str = "W") -> pd.DataFrame:
        """
        Resample daily candles to a higher timeframe.

        Args:
            df:        DataFrame from get_candles() (must have date, open, high, low, close, volume).
            timeframe: Pandas offset alias — "W" (weekly), "ME" (monthly),
                       "QE" (quarterly), "YE" (yearly).

        Returns:
            Resampled DataFrame with the same columns.
        """
        tmp = df.set_index("date")
        resampled = tmp.resample(timeframe).agg({
            "open": "first",
            "high": "max",
            "low": "min",
            "close": "last",
            "volume": "sum",
        }).dropna(subset=["open"])

        resampled = resampled.reset_index()
        return resampled

    def to_csv(self, df: pd.DataFrame, path: str) -> None:
        df.to_csv(path, index=False)


def main():
    parser = argparse.ArgumentParser(description="Download Dukascopy daily candles")
    parser.add_argument("--pair", default="EUR-USD")
    parser.add_argument("--from", dest="year_from", type=int, default=2018)
    parser.add_argument("--to", dest="year_to", type=int, default=None)
    parser.add_argument("--side", default="BID", choices=["BID", "ASK"])
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    dl = DukascopyDownloader()
    df = dl.get_candles(args.pair, args.year_from, args.year_to, args.side)

    print(f"{len(df)} candles:")
    print(df.head(10).to_string(index=False))

    label = f"{args.year_from}-{args.year_to}" if args.year_to else str(args.year_from)
    out = args.output or f"{args.pair}_{label}.csv"
    dl.to_csv(df, out)
    print(f"\nSaved to {out}")


if __name__ == "__main__":
    main()
