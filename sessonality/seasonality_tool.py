"""
Seasonality analysis tool for LangGraph agents.
Supports DXY (Dollar Index) and S&P 500 historical monthly data.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from langchain_core.tools import tool

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MONTH_NAMES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

_BASE = Path(__file__).parent

DATA_PATHS: dict[str, Path] = {
    "dxy":   _BASE / "data" / "dxy.csv",
    "sp500": _BASE / "data" / "SPX500USD.csv",
}

Instrument = Literal["dxy", "sp500"]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load(instrument: Instrument) -> pd.DataFrame:
    if instrument not in DATA_PATHS:
        raise ValueError(f"instrument must be one of {list(DATA_PATHS)}")
    df = pd.read_csv(DATA_PATHS[instrument])
    df["date"] = pd.to_datetime(df["time"], unit="s")
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["quarter"] = df["date"].dt.quarter
    df["decade"] = (df["year"] // 10) * 10
    df["return"] = df["close"].pct_change() * 100
    return df


def _win_rate(series: pd.Series) -> float:
    valid = series.dropna()
    return round((valid > 0).sum() / len(valid) * 100, 1) if len(valid) else float("nan")


def _month_label(month_int: int) -> str:
    return MONTH_NAMES[month_int - 1]


def _to_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Tool 1: Monthly seasonality statistics
# ---------------------------------------------------------------------------

@tool
def get_monthly_seasonality(instrument: str) -> str:
    """Return historical monthly seasonality statistics for an instrument.

    Args:
        instrument: 'dxy' for the US Dollar Index or 'sp500' for the S&P 500.

    Returns:
        JSON with per-month mean return, median return, std dev, win rate,
        number of observations, and positive/negative month counts.
    """
    df = _load(instrument)  # type: ignore[arg-type]

    result = {}
    for m in range(1, 13):
        data = df[df["month"] == m]["return"].dropna()
        if data.empty:
            continue
        result[_month_label(m)] = {
            "month_number": m,
            "mean_return_pct": round(float(data.mean()), 3),
            "median_return_pct": round(float(data.median()), 3),
            "std_dev_pct": round(float(data.std()), 3),
            "win_rate_pct": _win_rate(data),
            "positive_months": int((data > 0).sum()),
            "negative_months": int((data < 0).sum()),
            "n_observations": int(len(data)),
        }

    date_range = {
        "from": df["date"].min().strftime("%Y-%m"),
        "to": df["date"].max().strftime("%Y-%m"),
    }
    return _to_json({"instrument": instrument, "date_range": date_range, "monthly_stats": result})


# ---------------------------------------------------------------------------
# Tool 2: Quarterly seasonality statistics
# ---------------------------------------------------------------------------

@tool
def get_quarterly_seasonality(instrument: str) -> str:
    """Return historical quarterly seasonality statistics for an instrument.

    Args:
        instrument: 'dxy' for the US Dollar Index or 'sp500' for the S&P 500.

    Returns:
        JSON with per-quarter mean return, median return, std dev, win rate,
        and number of observations.
    """
    df = _load(instrument)  # type: ignore[arg-type]

    quarter_labels = {
        1: "Q1 (Ene-Mar)",
        2: "Q2 (Abr-Jun)",
        3: "Q3 (Jul-Sep)",
        4: "Q4 (Oct-Dic)",
    }
    result = {}
    for q, label in quarter_labels.items():
        data = df[df["quarter"] == q]["return"].dropna()
        if data.empty:
            continue
        result[label] = {
            "quarter_number": q,
            "mean_return_pct": round(float(data.mean()), 3),
            "median_return_pct": round(float(data.median()), 3),
            "std_dev_pct": round(float(data.std()), 3),
            "win_rate_pct": _win_rate(data),
            "n_observations": int(len(data)),
        }

    return _to_json({"instrument": instrument, "quarterly_stats": result})


# ---------------------------------------------------------------------------
# Tool 3: Seasonality summary (best / worst months + key patterns)
# ---------------------------------------------------------------------------

@tool
def get_seasonality_summary(instrument: str) -> str:
    """Return a concise seasonality summary: best/worst months, half-year breakdown,
    best/worst quarter, and (for sp500) the Sell-in-May split.

    Args:
        instrument: 'dxy' for the US Dollar Index or 'sp500' for the S&P 500.

    Returns:
        JSON with best_months, worst_months, half_year_comparison,
        best_quarter, worst_quarter, and (sp500 only) sell_in_may.
    """
    df = _load(instrument)  # type: ignore[arg-type]

    avg_returns = df.groupby("month")["return"].mean()
    win_rates = df.groupby("month")["return"].apply(_win_rate)

    def month_entry(m: int) -> dict:
        return {
            "month": _month_label(m),
            "mean_return_pct": round(float(avg_returns[m]), 3),
            "win_rate_pct": float(win_rates[m]),
        }

    best_months  = [month_entry(m) for m in avg_returns.nlargest(3).index]
    worst_months = [month_entry(m) for m in avg_returns.nsmallest(3).index]

    h1 = round(float(avg_returns[avg_returns.index.isin(range(1, 7))].sum()), 3)
    h2 = round(float(avg_returns[avg_returns.index.isin(range(7, 13))].sum()), 3)

    q_avg = df.groupby("quarter")["return"].mean()
    quarter_labels = {1: "Q1 (Ene-Mar)", 2: "Q2 (Abr-Jun)", 3: "Q3 (Jul-Sep)", 4: "Q4 (Oct-Dic)"}

    summary: dict = {
        "instrument": instrument,
        "best_months": best_months,
        "worst_months": worst_months,
        "half_year_comparison": {
            "H1_Ene_Jun_pct": h1,
            "H2_Jul_Dic_pct": h2,
        },
        "best_quarter": {
            "label": quarter_labels[int(q_avg.idxmax())],
            "mean_return_pct": round(float(q_avg.max()), 3),
        },
        "worst_quarter": {
            "label": quarter_labels[int(q_avg.idxmin())],
            "mean_return_pct": round(float(q_avg.min()), 3),
        },
    }

    if instrument == "sp500":
        hold_months = [11, 12, 1, 2, 3, 4]
        sell_months = [5, 6, 7, 8, 9, 10]
        hold_ret = df[df["month"].isin(hold_months)]["return"]
        sell_ret = df[df["month"].isin(sell_months)]["return"]
        summary["sell_in_may"] = {
            "nov_apr_mean_pct": round(float(hold_ret.mean()), 3),
            "nov_apr_win_rate_pct": _win_rate(hold_ret),
            "may_oct_mean_pct": round(float(sell_ret.mean()), 3),
            "may_oct_win_rate_pct": _win_rate(sell_ret),
        }

    return _to_json(summary)


# ---------------------------------------------------------------------------
# Tool 4: Decade seasonality breakdown
# ---------------------------------------------------------------------------

@tool
def get_decade_seasonality(instrument: str) -> str:
    """Return average monthly returns broken down by decade.

    Args:
        instrument: 'dxy' for the US Dollar Index or 'sp500' for the S&P 500.

    Returns:
        JSON mapping each decade to its per-month average return (%).
    """
    df = _load(instrument)  # type: ignore[arg-type]

    pivot = df.groupby(["decade", "month"])["return"].mean().unstack()
    pivot.columns = [_month_label(int(c)) for c in pivot.columns]

    result: dict[str, dict[str, float]] = {}
    for decade, row in pivot.iterrows():
        result[str(int(decade)) + "s"] = {
            month: round(float(val), 3) if not np.isnan(val) else None
            for month, val in row.items()
        }

    return _to_json({"instrument": instrument, "decade_breakdown": result})


# ---------------------------------------------------------------------------
# Tool 5: Cumulative seasonality curve
# ---------------------------------------------------------------------------

@tool
def get_cumulative_seasonality(instrument: str) -> str:
    """Return the average intra-year cumulative return path (seasonality curve).

    Each value represents the cumulative sum of average monthly returns from
    January through that month, showing when a year tends to gain or lose.

    Args:
        instrument: 'dxy' for the US Dollar Index or 'sp500' for the S&P 500.

    Returns:
        JSON list of {month, cumulative_return_pct} objects ordered Jan → Dec.
    """
    df = _load(instrument)  # type: ignore[arg-type]

    avg_returns = df.groupby("month")["return"].mean()
    cumulative = avg_returns.cumsum()

    curve = [
        {
            "month": _month_label(m),
            "month_number": m,
            "avg_return_pct": round(float(avg_returns[m]), 3),
            "cumulative_return_pct": round(float(cumulative[m]), 3),
        }
        for m in range(1, 13)
        if m in cumulative.index
    ]

    return _to_json({"instrument": instrument, "seasonality_curve": curve})


# ---------------------------------------------------------------------------
# Tool 6: Single-month detail
# ---------------------------------------------------------------------------

@tool
def get_month_detail(instrument: str, month: int) -> str:
    """Return full historical detail for a specific calendar month.

    Args:
        instrument: 'dxy' or 'sp500'.
        month: Integer from 1 (January) to 12 (December).

    Returns:
        JSON with summary stats plus a year-by-year breakdown of returns
        for that month, sorted chronologically.
    """
    if not 1 <= month <= 12:
        return _to_json({"error": "month must be between 1 and 12"})

    df = _load(instrument)  # type: ignore[arg-type]
    data = df[df["month"] == month][["year", "return"]].dropna().sort_values("year")

    year_returns = [
        {"year": int(r["year"]), "return_pct": round(float(r["return"]), 3)}
        for _, r in data.iterrows()
    ]

    returns = data["return"]
    summary = {
        "month": _month_label(month),
        "month_number": month,
        "mean_return_pct": round(float(returns.mean()), 3),
        "median_return_pct": round(float(returns.median()), 3),
        "std_dev_pct": round(float(returns.std()), 3),
        "win_rate_pct": _win_rate(returns),
        "best_year": year_returns[int(returns.argmax())]["year"] if not returns.empty else None,
        "best_return_pct": round(float(returns.max()), 3) if not returns.empty else None,
        "worst_year": year_returns[int(returns.argmin())]["year"] if not returns.empty else None,
        "worst_return_pct": round(float(returns.min()), 3) if not returns.empty else None,
        "n_observations": int(len(returns)),
    }

    return _to_json({
        "instrument": instrument,
        "summary": summary,
        "year_by_year": year_returns,
    })


# ---------------------------------------------------------------------------
# Convenience export: list of all tools ready to bind to a LangGraph agent
# ---------------------------------------------------------------------------

SEASONALITY_TOOLS = [
    get_monthly_seasonality,
    get_quarterly_seasonality,
    get_seasonality_summary,
    get_decade_seasonality,
    get_cumulative_seasonality,
    get_month_detail,
]


# ---------------------------------------------------------------------------
# Quick smoke-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    for instr in ("sp500", "dxy"):
        print(f"\n{'='*60}")
        print(f"  SUMMARY — {instr.upper()}")
        print('='*60)
        print(get_seasonality_summary.invoke({"instrument": instr}))
