"""
Volatility regime classifier for DOR Assets.

Classifies the current volatility environment of an asset as
low / normal / high / extreme based on a z-score and percentile
of recent realized volatility relative to its own rolling history.

Usage:
    from volatility_regime import classify_volatility_regime

    result = classify_volatility_regime("EURUSD", timeframe="Daily")
"""

import os
from typing import Literal

import pandas as pd
from scipy import stats as sp
from langchain_core.tools import tool

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Pip multiplier: converts raw price difference (high - low) to pips per asset.
# EURUSD/GBPUSD/etc: 1 pip = 0.0001  →  multiplier = 10 000
# USDJPY:            1 pip = 0.01    →  multiplier =    100
# XAUUSD:            1 pip = 0.10    →  multiplier =     10
# Indices (SP500, NASDAQ100): quoted in points, no pip conversion needed.
PIP_MULTIPLIERS: dict[str, float] = {
    "EURUSD":   10_000.0,
    "GBPUSD":   10_000.0,
    "USDCAD":   10_000.0,
    "USDCHF":   10_000.0,
    "AUDUSD":   10_000.0,
    "NZDUSD":   10_000.0,
    "USDJPY":      100.0,
    "XAUUSD":       10.0,
    "SP500":          1.0,
    "NASDAQ100":      1.0,
}
_DEFAULT_PIP_MULTIPLIER = 10_000.0

Regime = Literal["low", "normal", "high", "extreme"]


# ---------------------------------------------------------------------------
# Public pure functions
# ---------------------------------------------------------------------------

def load_local_csv(asset: str, timeframe: str) -> pd.DataFrame:
    """
    Load a locally saved OHLCV CSV from data/{asset}/{asset}{timeframe}.csv.

    Args:
        asset:     Asset symbol in uppercase, e.g. "EURUSD", "USDJPY".
        timeframe: "Daily", "Weekly", or "Monthly".

    Returns:
        DataFrame with columns [date, open, high, low, close, volume].

    Raises:
        FileNotFoundError: if the CSV file does not exist.
    """
    path = os.path.join(_BASE_DIR, "data", asset, f"{asset}{timeframe}.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"No local CSV found at '{path}'. "
            f"Run download_candles for {asset} first."
        )
    return pd.read_csv(path, parse_dates=["date"])


def classify_volatility_regime(
    asset: str,
    timeframe: str = "Daily",
    lookback_recent: int = 20,
    lookback_historical: int = 252,
) -> dict:
    """
    Classify the current volatility regime of an asset.

    The regime is determined by comparing recent realized volatility (std of
    the last `lookback_recent` C2C returns) against a distribution of rolling
    volatilities built from the last `lookback_historical` periods.

    Args:
        asset:               Asset symbol, e.g. "EURUSD", "GBPUSD", "USDJPY",
                             "XAUUSD", "SP500", "NASDAQ100".
        timeframe:           "Daily" (default) or "Weekly".
        lookback_recent:     Window for current realized vol and the rolling-std
                             window used to build the historical distribution (default 20).
        lookback_historical: Number of rolling-vol observations used to build
                             the reference distribution (default 252).

    Returns:
        {
            "asset":                    str,
            "timeframe":                str,
            "as_of":                    str  (ISO date of last candle),
            "regime":                   "low" | "normal" | "high" | "extreme",
            "recent_realized_vol_pct":  float,
            "historical_mean_vol_pct":  float,
            "historical_std_vol_pct":   float,
            "z_score":                  float,
            "percentile":               int   (1-99),
            "atr_recent_pips":          float,
            "interpretation":           str,
        }

    Raises:
        FileNotFoundError: if the CSV for the asset does not exist.
        ValueError:        if there is insufficient data for the lookback periods.
    """
    # ── 1. Load and sort data ──────────────────────────────────────────────
    df = load_local_csv(asset, timeframe)
    df = df.sort_values("date").reset_index(drop=True)

    # ── 2. C2C returns (percentage, standard backward-looking formula) ─────
    df["c2c"] = 100.0 * (df["close"] - df["close"].shift(1)) / df["close"].shift(1)
    df = df.dropna(subset=["c2c"]).reset_index(drop=True)

    # ── 3. Validate data sufficiency ──────────────────────────────────────
    # Rolling std(window=lookback_recent) produces its first valid value at
    # index lookback_recent-1, so valid rolling values = len(df) - lookback_recent + 1.
    # We need at least lookback_historical valid rolling values.
    min_rows = lookback_historical + lookback_recent - 1
    if len(df) < min_rows:
        raise ValueError(
            f"Insufficient data for {asset} {timeframe}: need at least {min_rows} "
            f"return observations (lookback_recent={lookback_recent} + "
            f"lookback_historical={lookback_historical} - 1), got {len(df)}. "
            "Download more history first."
        )

    # ── 4. Recent realized volatility ─────────────────────────────────────
    recent_vol = float(df["c2c"].iloc[-lookback_recent:].std(ddof=1))

    # ── 5. Historical rolling-vol distribution ────────────────────────────
    rolling_vol = df["c2c"].rolling(window=lookback_recent).std(ddof=1)
    hist_vol_series = rolling_vol.dropna().iloc[-lookback_historical:]

    hist_mean = float(hist_vol_series.mean())
    hist_std = float(hist_vol_series.std(ddof=1))

    if hist_std == 0.0:
        raise ValueError(
            f"Historical volatility std is zero for {asset} {timeframe} — "
            "all rolling-vol values are identical; cannot compute z-score."
        )

    # ── 6. Z-score and percentile ─────────────────────────────────────────
    z_score = float((recent_vol - hist_mean) / hist_std)
    raw_pct = sp.percentileofscore(hist_vol_series, recent_vol, kind="rank")
    percentile = int(max(1, min(99, round(raw_pct))))

    # ── 7. Regime classification (priority order: extreme → high → normal → low)
    regime: Regime
    if z_score >= 2.0 or percentile >= 95:
        regime = "extreme"
    elif z_score >= 1.0 and percentile >= 80:
        regime = "high"
    elif z_score >= -1.0 and percentile >= 20:
        regime = "normal"
    else:
        regime = "low"

    # ── 8. ATR in pips (mean H-L range of last 14 candles × pip multiplier)
    pip_mult = PIP_MULTIPLIERS.get(asset.upper(), _DEFAULT_PIP_MULTIPLIER)
    atr_window = df.tail(14)
    atr_pips = float((atr_window["high"] - atr_window["low"]).mean() * pip_mult)

    # ── 9. As-of date ─────────────────────────────────────────────────────
    as_of = pd.Timestamp(df["date"].iloc[-1]).date().isoformat()

    # ── 10. Human-readable interpretation ─────────────────────────────────
    interpretation = _build_interpretation(
        regime, asset, timeframe, z_score, percentile, recent_vol, atr_pips
    )

    return {
        "asset":                   asset,
        "timeframe":               timeframe,
        "as_of":                   as_of,
        "regime":                  regime,
        "recent_realized_vol_pct": round(recent_vol, 6),
        "historical_mean_vol_pct": round(hist_mean, 6),
        "historical_std_vol_pct":  round(hist_std, 6),
        "z_score":                 round(z_score, 4),
        "percentile":              percentile,
        "atr_recent_pips":         round(atr_pips, 2),
        "interpretation":          interpretation,
    }


# ---------------------------------------------------------------------------
# LangChain tool
# ---------------------------------------------------------------------------

@tool
def classify_volatility_regime_tool(
    asset: str,
    timeframe: str = "Daily",
    lookback_recent: int = 20,
    lookback_historical: int = 252,
) -> dict:
    """
    Classify the current volatility regime of an asset as low, normal, high, or extreme.

    Use this tool when you need to understand whether an asset is currently
    experiencing suppressed, typical, elevated, or extreme volatility relative
    to its own history. This is useful for:
    - Sizing positions (wider ranges in high/extreme regimes)
    - Adjusting stop-loss distances (ATR in pips is included in the output)
    - Interpreting DOR statistics in the correct volatility context
    - Deciding whether standard probability models apply

    The tool loads a locally saved CSV (run download_candles first), computes
    close-to-close returns, and compares recent realized volatility against a
    rolling-vol reference distribution via z-score and percentile.

    Args:
        asset: Asset symbol in uppercase. Supported: "EURUSD", "GBPUSD", "USDJPY",
               "XAUUSD", "SP500", "NASDAQ100", and other pairs with a local CSV.
        timeframe: Candle timeframe — "Daily" (default) or "Weekly".
        lookback_recent: Periods used to compute current realized vol and as the
                         rolling-std window (default 20).
        lookback_historical: Periods forming the historical reference distribution
                             of rolling volatilities (default 252 ≈ 1 trading year).

    Returns:
        Dictionary with keys:
            asset, timeframe, as_of (ISO date), regime ("low"|"normal"|"high"|"extreme"),
            recent_realized_vol_pct, historical_mean_vol_pct, historical_std_vol_pct,
            z_score, percentile (1-99), atr_recent_pips, interpretation.
    """
    return classify_volatility_regime(asset, timeframe, lookback_recent, lookback_historical)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _build_interpretation(
    regime: Regime,
    asset: str,
    timeframe: str,
    z: float,
    pct: int,
    vol: float,
    atr: float,
) -> str:
    templates: dict[Regime, str] = {
        "low": (
            f"Volatility is currently suppressed for {asset} ({timeframe}). "
            f"Z-score {z:+.2f} at the {pct}th percentile signals calm conditions "
            f"(recent realized vol {vol:.3f}%, ATR ~{atr:.1f} pips). "
            "Mean reversion toward higher volatility is historically likely from this regime."
        ),
        "normal": (
            f"Volatility is within its normal historical range for {asset} ({timeframe}). "
            f"Z-score {z:+.2f} at the {pct}th percentile — squarely in the typical distribution "
            f"(recent realized vol {vol:.3f}%, ATR ~{atr:.1f} pips). "
            "Standard DOR probability frameworks apply."
        ),
        "high": (
            f"Elevated volatility detected for {asset} ({timeframe}). "
            f"Z-score {z:+.2f} at the {pct}th percentile indicates conditions above typical levels "
            f"(recent realized vol {vol:.3f}%, ATR ~{atr:.1f} pips). "
            "Expand risk parameters and widen distribution expectations accordingly."
        ),
        "extreme": (
            f"Extreme volatility regime for {asset} ({timeframe}). "
            f"Z-score {z:+.2f} at the {pct}th percentile marks an exceptional market environment "
            f"(recent realized vol {vol:.3f}%, ATR ~{atr:.1f} pips). "
            "Standard statistical models may significantly underestimate tail risk."
        ),
    }
    return templates[regime]
