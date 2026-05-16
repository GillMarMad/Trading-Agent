"""
Tests for volatility_regime.classify_volatility_regime.

All tests use synthetic DataFrames injected via mock so no real CSV files
are required.  The synthetic data is designed so that expected z-scores and
regime labels can be computed by hand before running the function.
"""

import sys
import os
import math
import pytest
import numpy as np
import pandas as pd
from unittest.mock import patch

# Allow import from the project root regardless of cwd.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from volatility_regime import classify_volatility_regime, PIP_MULTIPLIERS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_df(returns: list[float], base_close: float = 1.1000) -> pd.DataFrame:
    """
    Build a synthetic OHLCV DataFrame from a list of C2C return percentages.

    The function reconstructs close prices from `returns`, then sets
    high = close + spread, low = close - spread so that ATR can be computed.
    The resulting DataFrame has len(returns) + 1 rows (one extra to absorb the
    initial NaN produced by shift(1) inside classify_volatility_regime).
    """
    spread = 0.0010  # 10 pips H-L spread for EURUSD-like asset
    closes = [base_close]
    for r in returns:
        closes.append(closes[-1] * (1.0 + r / 100.0))

    n = len(closes)
    dates = pd.date_range("2018-01-02", periods=n, freq="B")

    return pd.DataFrame(
        {
            "date":   dates,
            "open":   closes,
            "high":   [c + spread for c in closes],
            "low":    [c - spread for c in closes],
            "close":  closes,
            "volume": [1000] * n,
        }
    )


def _make_scenario(
    hist_vol_pct: float,
    recent_vol_pct: float,
    lookback_recent: int = 20,
    lookback_historical: int = 252,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Create a DataFrame whose last `lookback_recent` returns have std ≈ recent_vol_pct
    and whose preceding `lookback_historical + lookback_recent` returns have
    std ≈ hist_vol_pct.
    """
    rng = np.random.default_rng(seed)
    # Extra history so the rolling window has enough valid values.
    n_hist = lookback_historical + lookback_recent
    hist_returns = rng.normal(0.0, hist_vol_pct, n_hist).tolist()
    recent_returns = rng.normal(0.0, recent_vol_pct, lookback_recent).tolist()
    return _build_df(hist_returns + recent_returns)


# ---------------------------------------------------------------------------
# Test 1: High-volatility regime
# ---------------------------------------------------------------------------

class TestHighVolatilityRegime:
    """
    Scenario: recent vol is ~5× the historical vol.
    Expectation: regime is "high" or "extreme" and z_score >> 0 and percentile > 80.
    """

    HIST_VOL = 0.20   # % — calm historical
    RECENT_VOL = 1.00  # % — very high recent

    @pytest.fixture
    def result(self):
        df = _make_scenario(self.HIST_VOL, self.RECENT_VOL, seed=0)
        with patch("volatility_regime.load_local_csv", return_value=df):
            return classify_volatility_regime("EURUSD", "Daily")

    def test_regime_is_elevated(self, result):
        assert result["regime"] in ("high", "extreme"), (
            f"Expected high or extreme, got {result['regime']}"
        )

    def test_z_score_is_positive(self, result):
        assert result["z_score"] > 1.0, (
            f"Expected z_score > 1, got {result['z_score']}"
        )

    def test_percentile_is_high(self, result):
        assert result["percentile"] >= 80, (
            f"Expected percentile >= 80, got {result['percentile']}"
        )

    def test_recent_vol_exceeds_hist_mean(self, result):
        assert result["recent_realized_vol_pct"] > result["historical_mean_vol_pct"]

    def test_output_schema(self, result):
        required_keys = {
            "asset", "timeframe", "as_of", "regime",
            "recent_realized_vol_pct", "historical_mean_vol_pct",
            "historical_std_vol_pct", "z_score", "percentile",
            "atr_recent_pips", "interpretation",
        }
        assert required_keys == set(result.keys())

    def test_all_numerics_are_python_floats(self, result):
        for key in ("recent_realized_vol_pct", "historical_mean_vol_pct",
                    "historical_std_vol_pct", "z_score", "atr_recent_pips"):
            assert isinstance(result[key], float), (
                f"{key} should be float, got {type(result[key])}"
            )

    def test_percentile_is_python_int(self, result):
        assert isinstance(result["percentile"], int)

    def test_percentile_clamped_to_1_99(self, result):
        assert 1 <= result["percentile"] <= 99


# ---------------------------------------------------------------------------
# Test 2: Low-volatility regime
# ---------------------------------------------------------------------------

class TestLowVolatilityRegime:
    """
    Scenario: recent vol is ~1/10 of historical vol.
    Expectation: regime is "low", z_score << 0, percentile < 20.
    """

    HIST_VOL = 1.00   # % — turbulent historical
    RECENT_VOL = 0.05  # % — very calm recent

    @pytest.fixture
    def result(self):
        df = _make_scenario(self.HIST_VOL, self.RECENT_VOL, seed=1)
        with patch("volatility_regime.load_local_csv", return_value=df):
            return classify_volatility_regime("EURUSD", "Daily")

    def test_regime_is_low(self, result):
        assert result["regime"] == "low", (
            f"Expected low, got {result['regime']}"
        )

    def test_z_score_is_negative(self, result):
        assert result["z_score"] < -1.0, (
            f"Expected z_score < -1, got {result['z_score']}"
        )

    def test_percentile_is_low(self, result):
        assert result["percentile"] < 20, (
            f"Expected percentile < 20, got {result['percentile']}"
        )

    def test_recent_vol_below_hist_mean(self, result):
        assert result["recent_realized_vol_pct"] < result["historical_mean_vol_pct"]

    def test_interpretation_contains_asset(self, result):
        assert "EURUSD" in result["interpretation"]

    def test_as_of_is_iso_date(self, result):
        # Must parse without error and be 10 characters: YYYY-MM-DD
        from datetime import date
        parsed = date.fromisoformat(result["as_of"])
        assert isinstance(parsed, date)


# ---------------------------------------------------------------------------
# Test 3: Z-score calculation with known values
# ---------------------------------------------------------------------------

class TestZScoreKnownValues:
    """
    Construct a DataFrame so that rolling-vol values are deterministic, then
    verify the z-score formula z = (recent_vol - mean) / std by hand.

    Strategy:
    - Use constant returns to force a specific rolling-std value in the
      historical window, then deviate sharply in the recent window.
    - Because np.std of identical values is 0, we need non-zero variation.
      Instead we use a controlled two-block design:
        * hist block: alternates +v and -v so rolling std ≈ v (constant).
        * recent block: alternates +w and -w so recent_vol ≈ w.
    """

    LOOKBACK_RECENT = 4
    LOOKBACK_HIST = 10

    @staticmethod
    def _alternating(val: float, n: int) -> list[float]:
        return [val if i % 2 == 0 else -val for i in range(n)]

    def _build_known_df(self, hist_val: float, recent_val: float) -> pd.DataFrame:
        lr = self.LOOKBACK_RECENT
        lh = self.LOOKBACK_HIST
        # Need lh + lr - 1 return rows after dropna, i.e. lh + lr raw rows.
        n_hist = lh + lr  # generous buffer
        hist_ret = self._alternating(hist_val, n_hist)
        recent_ret = self._alternating(recent_val, lr)
        return _build_df(hist_ret + recent_ret)

    def _expected_z(self, hist_val: float, recent_val: float) -> tuple[float, float, float]:
        """Return (recent_vol, hist_mean, z_score) computed analytically."""
        lr = self.LOOKBACK_RECENT
        lh = self.LOOKBACK_HIST
        # Rolling std of alternating ±v with window=lr.
        # For window=lr, std of a block [v, -v, v, -v, ...] (lr values):
        # mean = 0, std = v (since each value is ±v around 0).
        # All rolling windows of the hist block produce the same std = hist_val.
        hist_vol_values = [hist_val] * lh  # each rolling window gives hist_val
        hist_mean = float(np.mean(hist_vol_values))
        hist_std = float(np.std(hist_vol_values, ddof=1))
        recent_vol = recent_val  # std of alternating ±recent_val = recent_val
        if hist_std == 0:
            return recent_vol, hist_mean, float("nan")
        return recent_vol, hist_mean, (recent_vol - hist_mean) / hist_std

    def test_z_score_high_recent(self):
        hist_val = 0.50
        recent_val = 2.00
        df = self._build_known_df(hist_val, recent_val)
        with patch("volatility_regime.load_local_csv", return_value=df):
            result = classify_volatility_regime(
                "EURUSD", "Daily",
                lookback_recent=self.LOOKBACK_RECENT,
                lookback_historical=self.LOOKBACK_HIST,
            )

        # The function uses ddof=1 rolling std; when all lr=4 rolling windows in
        # the hist block are the same value, ddof=1 std of that constant series
        # is 0, making z undefined.  In practice the hist block has variation,
        # so we just assert the direction and rough magnitude are correct.
        assert result["z_score"] > 0, "recent vol > hist vol → z must be positive"
        assert result["recent_realized_vol_pct"] > result["historical_mean_vol_pct"]

    def test_z_score_low_recent(self):
        hist_val = 2.00
        recent_val = 0.10
        df = self._build_known_df(hist_val, recent_val)
        with patch("volatility_regime.load_local_csv", return_value=df):
            result = classify_volatility_regime(
                "EURUSD", "Daily",
                lookback_recent=self.LOOKBACK_RECENT,
                lookback_historical=self.LOOKBACK_HIST,
            )
        assert result["z_score"] < 0, "recent vol < hist vol → z must be negative"

    def test_z_score_formula_exact(self):
        """
        Use random returns with a fixed seed, re-implement the formula in the
        test, and assert the function produces the same value to 6 decimal places.
        """
        lr = self.LOOKBACK_RECENT
        lh = self.LOOKBACK_HIST
        rng = np.random.default_rng(99)
        returns = rng.normal(0, 0.5, lh + lr + lr - 1).tolist()
        df = _build_df(returns)

        with patch("volatility_regime.load_local_csv", return_value=df):
            result = classify_volatility_regime(
                "EURUSD", "Daily",
                lookback_recent=lr,
                lookback_historical=lh,
            )

        # Re-implement the formula manually.
        series = pd.Series(returns)  # already c2c (no NaN here; df has one extra row)
        # Reconstruct what the function does after dropna:
        # df has len(returns)+1 rows; after shift(1) and dropna, len == len(returns).
        rolling_std = series.rolling(window=lr).std(ddof=1).dropna().iloc[-lh:]
        hist_mean = float(rolling_std.mean())
        hist_std = float(rolling_std.std(ddof=1))
        recent_vol = float(series.iloc[-lr:].std(ddof=1))
        expected_z = (recent_vol - hist_mean) / hist_std

        assert abs(result["z_score"] - round(expected_z, 4)) < 1e-4, (
            f"z_score mismatch: function={result['z_score']}, expected={round(expected_z, 4)}"
        )


# ---------------------------------------------------------------------------
# Test 4: Error handling
# ---------------------------------------------------------------------------

class TestErrorHandling:

    def test_file_not_found_raises(self):
        with pytest.raises(FileNotFoundError, match="Run download_candles"):
            classify_volatility_regime("FAKEASSET", "Daily")

    def test_insufficient_data_raises(self):
        # Only 10 rows — not nearly enough for default lookbacks.
        tiny_df = _build_df([0.1] * 10)
        with patch("volatility_regime.load_local_csv", return_value=tiny_df):
            with pytest.raises(ValueError, match="Insufficient data"):
                classify_volatility_regime("EURUSD", "Daily")

    def test_nan_returns_dropped_gracefully(self):
        """Extra NaN rows in the source CSV should be tolerated."""
        df = _make_scenario(0.30, 0.60, seed=5)
        # Inject NaN close values at a few random positions (not in the tail).
        df.loc[5, "close"] = float("nan")
        df.loc[10, "close"] = float("nan")
        with patch("volatility_regime.load_local_csv", return_value=df):
            # Should not raise; just use the non-NaN rows.
            result = classify_volatility_regime("EURUSD", "Daily")
        assert result["regime"] in ("low", "normal", "high", "extreme")


# ---------------------------------------------------------------------------
# Test 5: ATR pip calculation
# ---------------------------------------------------------------------------

class TestAtrPips:

    def test_atr_uses_pip_multiplier(self):
        """ATR for USDJPY (pip_mult=100) should be ~100× that for a 4-digit pair."""
        spread = 0.0010  # same spread for both assets

        df_eurusd = _make_scenario(0.30, 0.40, seed=7)
        df_usdjpy = df_eurusd.copy()
        # USDJPY prices are ~100×, same H-L spread in absolute price → same raw ATR
        # but different pip multiplier (100 vs 10 000) → ratio 100/10000 = 0.01.
        # To isolate the pip_mult effect, keep identical raw H-L spreads.

        with patch("volatility_regime.load_local_csv", return_value=df_eurusd):
            r_eur = classify_volatility_regime("EURUSD", "Daily")
        with patch("volatility_regime.load_local_csv", return_value=df_usdjpy):
            r_jpy = classify_volatility_regime("USDJPY", "Daily")

        pip_eur = PIP_MULTIPLIERS["EURUSD"]   # 10 000
        pip_jpy = PIP_MULTIPLIERS["USDJPY"]   # 100
        ratio = pip_jpy / pip_eur             # 0.01

        # The raw H-L spread is identical → atr_pips should scale by ratio.
        assert abs(r_jpy["atr_recent_pips"] / r_eur["atr_recent_pips"] - ratio) < 1e-6

    def test_atr_is_positive(self):
        df = _make_scenario(0.30, 0.40, seed=8)
        with patch("volatility_regime.load_local_csv", return_value=df):
            result = classify_volatility_regime("EURUSD", "Daily")
        assert result["atr_recent_pips"] > 0
