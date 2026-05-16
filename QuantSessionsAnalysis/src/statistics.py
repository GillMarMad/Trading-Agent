"""Aggregate statistics from breakout results."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .breakout_analyzer import BreakoutResult


def _results_to_df(results: list[BreakoutResult], asset: str = "") -> pd.DataFrame:
    """Flatten a list of BreakoutResult into a DataFrame."""
    rows = []
    for r in results:
        rows.append({
            "asset": asset,
            "date": r.session_range.date,
            "session": r.session_range.session,
            "range_high": r.session_range.range_high,
            "range_low": r.session_range.range_low,
            "range_size_pips": r.session_range.range_size_pips,
            "num_candles": r.session_range.num_candles,
            "breakout_direction": r.breakout_direction,
            "breakout_time": r.breakout_time,
            "breakout_price": r.breakout_price,
            "max_favorable_excursion": r.max_favorable_excursion,
            "max_adverse_excursion": r.max_adverse_excursion,
            "drawdown_to_mfe": r.drawdown_to_mfe,
            "reward_risk_ratio": r.reward_risk_ratio,
            "close_at_session_end": r.close_at_session_end,
            "net_movement_pips": r.net_movement_pips,
            "net_movement_pct": r.net_movement_pct,
            "post_breakout_candles": r.post_breakout_candles,
        })
    return pd.DataFrame(rows)


def compute_session_stats(
    results: list[BreakoutResult], asset: str = ""
) -> pd.DataFrame:
    """Compute aggregated statistics grouped by (asset, session).

    Returns a DataFrame indexed by (asset, session) with breakout counts,
    percentages, average range size, excursion stats, and a composite score.
    """
    df = _results_to_df(results, asset)
    if df.empty:
        return pd.DataFrame()

    groups = df.groupby(["asset", "session"])

    stats_rows = []
    for (a, sess), g in groups:
        total = len(g)
        up = g[g["breakout_direction"] == "up"]
        down = g[g["breakout_direction"] == "down"]
        no_bo = g[g["breakout_direction"].isna()]

        up_count = len(up)
        down_count = len(down)
        no_bo_count = len(no_bo)

        stats_rows.append({
            "asset": a,
            "session": sess,
            "total_ranges": total,
            "breakout_up_count": up_count,
            "breakout_down_count": down_count,
            "no_breakout_count": no_bo_count,
            "breakout_up_pct": round(up_count / total * 100, 1) if total else 0,
            "breakout_down_pct": round(down_count / total * 100, 1) if total else 0,
            "avg_range_size_pips": round(g["range_size_pips"].mean(), 2),
            "avg_favorable_excursion_up": round(up["max_favorable_excursion"].mean(), 2) if up_count else 0,
            "avg_favorable_excursion_down": round(down["max_favorable_excursion"].mean(), 2) if down_count else 0,
            "median_favorable_excursion_up": round(up["max_favorable_excursion"].median(), 2) if up_count else 0,
            "median_favorable_excursion_down": round(down["max_favorable_excursion"].median(), 2) if down_count else 0,
            "std_favorable_excursion_up": round(up["max_favorable_excursion"].std(), 2) if up_count > 1 else 0,
            "std_favorable_excursion_down": round(down["max_favorable_excursion"].std(), 2) if down_count > 1 else 0,
            "avg_net_movement_up": round(up["net_movement_pips"].mean(), 2) if up_count else 0,
            "avg_net_movement_down": round(down["net_movement_pips"].mean(), 2) if down_count else 0,
            "avg_adverse_excursion": round(g["max_adverse_excursion"].mean(), 2),
            "avg_drawdown_to_mfe_up": round(up["drawdown_to_mfe"].mean(), 2) if up_count else 0,
            "avg_drawdown_to_mfe_down": round(down["drawdown_to_mfe"].mean(), 2) if down_count else 0,
            "std_drawdown_to_mfe_up": round(up["drawdown_to_mfe"].std(), 2) if up_count > 1 else 0,
            "std_drawdown_to_mfe_down": round(down["drawdown_to_mfe"].std(), 2) if down_count > 1 else 0,
            "avg_reward_risk_ratio_up": round(up["reward_risk_ratio"].mean(), 2) if up_count else 0,
            "avg_reward_risk_ratio_down": round(down["reward_risk_ratio"].mean(), 2) if down_count else 0,
            "median_reward_risk_ratio_up": round(up["reward_risk_ratio"].median(), 2) if up_count else 0,
            "median_reward_risk_ratio_down": round(down["reward_risk_ratio"].median(), 2) if down_count else 0,
        })

        # Conservative R:R (1-std) for the last appended row
        r = stats_rows[-1]
        for d, prefix in [("up", "up"), ("down", "down")]:
            avg_mfe_d = r[f"avg_favorable_excursion_{prefix}"]
            avg_dd_d  = r[f"avg_drawdown_to_mfe_{prefix}"]
            std_dd_d  = r[f"std_drawdown_to_mfe_{prefix}"]
            cons_risk = avg_dd_d + std_dd_d
            r[f"rr_ratio_1std_{prefix}"] = round(avg_mfe_d / cons_risk, 2) if cons_risk > 0 else 0

    stats = pd.DataFrame(stats_rows)

    # Composite score: frequency * avg favorable excursion
    stats["best_session_score"] = round(
        (stats["breakout_up_pct"] + stats["breakout_down_pct"]) / 100
        * (stats["avg_favorable_excursion_up"] + stats["avg_favorable_excursion_down"]) / 2,
        2,
    )

    stats = stats.set_index(["asset", "session"])
    return stats


def compute_summary_table(stats: pd.DataFrame) -> pd.DataFrame:
    """Create a summary table ranking the best session per asset.

    Returns columns: asset, best_session, direction_bias, avg_move, confidence.
    """
    if stats.empty:
        return pd.DataFrame()

    rows = []
    for asset in stats.index.get_level_values("asset").unique():
        asset_stats = stats.loc[asset]
        best_idx = asset_stats["best_session_score"].idxmax()
        best = asset_stats.loc[best_idx]

        up_pct = best["breakout_up_pct"]
        down_pct = best["breakout_down_pct"]
        if up_pct > down_pct:
            bias = "bullish"
        elif down_pct > up_pct:
            bias = "bearish"
        else:
            bias = "neutral"

        avg_move = (best["avg_favorable_excursion_up"] + best["avg_favorable_excursion_down"]) / 2
        total_breakout_pct = up_pct + down_pct

        rows.append({
            "asset": asset,
            "best_session": best_idx,
            "direction_bias": bias,
            "avg_move": round(avg_move, 2),
            "confidence": round(total_breakout_pct, 1),
        })

    return pd.DataFrame(rows)


def compute_monthly_breakdown(
    results: list[BreakoutResult], asset: str = ""
) -> pd.DataFrame:
    """Compute monthly breakdown to detect seasonality.

    Returns a DataFrame with columns: asset, year_month, session,
    breakout_up_count, breakout_down_count, no_breakout_count,
    avg_favorable_excursion.
    """
    df = _results_to_df(results, asset)
    if df.empty:
        return pd.DataFrame()

    df["year_month"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)

    groups = df.groupby(["asset", "year_month", "session"])

    rows = []
    for (a, ym, sess), g in groups:
        up = g[g["breakout_direction"] == "up"]
        down = g[g["breakout_direction"] == "down"]
        no_bo = g[g["breakout_direction"].isna()]

        breakout_rows = g[g["breakout_direction"].notna()]
        avg_fav = round(breakout_rows["max_favorable_excursion"].mean(), 2) if len(breakout_rows) else 0

        rows.append({
            "asset": a,
            "year_month": ym,
            "session": sess,
            "breakout_up_count": len(up),
            "breakout_down_count": len(down),
            "no_breakout_count": len(no_bo),
            "avg_favorable_excursion": avg_fav,
        })

    return pd.DataFrame(rows)


def classify_reward_risk(
    results: list[BreakoutResult], asset: str = ""
) -> pd.DataFrame:
    """Classify each breakout by reward/risk ratio tier.

    Returns a DataFrame with columns: asset, session, classification, count, pct.
    """
    df = _results_to_df(results, asset)
    if df.empty:
        return pd.DataFrame()

    breakouts = df[df["breakout_direction"].notna()].copy()
    if breakouts.empty:
        return pd.DataFrame()

    def _tier(ratio: float) -> str:
        if ratio >= 3:
            return "Excellent"
        elif ratio >= 2:
            return "Good"
        elif ratio >= 1:
            return "Marginal"
        else:
            return "Poor"

    breakouts["classification"] = breakouts["reward_risk_ratio"].apply(_tier)

    rows = []
    for (a, sess), g in breakouts.groupby(["asset", "session"]):
        total = len(g)
        for tier in ["Excellent", "Good", "Marginal", "Poor"]:
            cnt = len(g[g["classification"] == tier])
            rows.append({
                "asset": a,
                "session": sess,
                "classification": tier,
                "count": cnt,
                "pct": round(cnt / total * 100, 1) if total else 0,
            })

    return pd.DataFrame(rows)


def compute_offset_comparison(
    results_by_offset: dict[int, list[BreakoutResult]],
    asset: str = "",
) -> pd.DataFrame:
    """Compare breakout statistics across multiple range-start offsets.

    Parameters
    ----------
    results_by_offset : ``{offset_minutes: [BreakoutResult, ...]}``.
    asset : Asset label used in the output DataFrame.

    Returns
    -------
    DataFrame indexed by (offset, session) with aggregate metrics.
    """
    rows = []
    for offset, res_list in sorted(results_by_offset.items()):
        df = _results_to_df(res_list, asset)
        if df.empty:
            continue
        for sess, g in df.groupby("session"):
            total = len(g)
            bo = g[g["breakout_direction"].notna()]
            bo_count = len(bo)
            no_bo_count = total - bo_count

            avg_mfe = round(bo["max_favorable_excursion"].mean(), 2) if bo_count else 0
            std_mfe = round(bo["max_favorable_excursion"].std(), 2) if bo_count > 1 else 0
            avg_dd  = round(bo["drawdown_to_mfe"].mean(), 2) if bo_count else 0
            std_dd  = round(bo["drawdown_to_mfe"].std(), 2) if bo_count > 1 else 0
            conservative_risk = avg_dd + std_dd
            rr_1std = round(avg_mfe / conservative_risk, 2) if conservative_risk > 0 else 0

            median_mfe = round(bo["max_favorable_excursion"].median(), 2) if bo_count else 0
            p25_mfe = round(bo["max_favorable_excursion"].quantile(0.25), 2) if bo_count else 0
            p75_mfe = round(bo["max_favorable_excursion"].quantile(0.75), 2) if bo_count else 0
            mad_mfe = round((bo["max_favorable_excursion"] - bo["max_favorable_excursion"].median()).abs().median(), 2) if bo_count else 0

            median_dd = round(bo["drawdown_to_mfe"].median(), 2) if bo_count else 0
            p25_dd = round(bo["drawdown_to_mfe"].quantile(0.25), 2) if bo_count else 0
            p75_dd = round(bo["drawdown_to_mfe"].quantile(0.75), 2) if bo_count else 0
            mad_dd = round((bo["drawdown_to_mfe"] - bo["drawdown_to_mfe"].median()).abs().median(), 2) if bo_count else 0

            rows.append({
                "offset": offset,
                "session": sess,
                "total_ranges": total,
                "breakout_rate": round(bo_count / total * 100, 1) if total else 0,
                "avg_range_size_pips": round(g["range_size_pips"].mean(), 2),
                "avg_mfe_pips": avg_mfe,
                "std_mfe_pips": std_mfe,
                "median_mfe_pips": median_mfe,
                "p25_mfe_pips": p25_mfe,
                "p75_mfe_pips": p75_mfe,
                "mad_mfe_pips": mad_mfe,
                "avg_reward_risk_ratio": round(bo["reward_risk_ratio"].mean(), 2) if bo_count else 0,
                "avg_drawdown_pips": avg_dd,
                "std_drawdown_pips": std_dd,
                "median_drawdown_pips": median_dd,
                "p25_drawdown_pips": p25_dd,
                "p75_drawdown_pips": p75_dd,
                "mad_drawdown_pips": mad_dd,
                "dd_plus_1std": round(conservative_risk, 2),
                "rr_ratio_1std": rr_1std,
                "avg_net_movement_pips": round(bo["net_movement_pips"].mean(), 2) if bo_count else 0,
                "no_breakout_pct": round(no_bo_count / total * 100, 1) if total else 0,
                "rr_p25_p75": round(p25_mfe / p75_dd, 2) if bo_count and p75_dd > 0 else 0,
            })

    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.set_index(["offset", "session"])
    return out


def compute_seasonal_stats(
    results: list[BreakoutResult],
    asset: str = "",
) -> pd.DataFrame:
    """Aggregate breakout metrics by calendar month (1-12) and session.

    Collapses all years so each month has a single row per session.

    Returns
    -------
    DataFrame indexed by (month, session).
    """
    df = _results_to_df(results, asset)
    if df.empty:
        return pd.DataFrame()

    df["month"] = pd.to_datetime(df["date"]).dt.month

    rows = []
    for (month, sess), g in df.groupby(["month", "session"]):
        total = len(g)
        bo = g[g["breakout_direction"].notna()]
        bo_count = len(bo)
        up_count = len(g[g["breakout_direction"] == "up"])
        down_count = len(g[g["breakout_direction"] == "down"])

        avg_mfe = round(bo["max_favorable_excursion"].mean(), 2) if bo_count else 0
        std_mfe = round(bo["max_favorable_excursion"].std(), 2) if bo_count > 1 else 0
        avg_dd  = round(bo["drawdown_to_mfe"].mean(), 2) if bo_count else 0
        std_dd  = round(bo["drawdown_to_mfe"].std(), 2) if bo_count > 1 else 0
        conservative_risk = avg_dd + std_dd
        rr_1std = round(avg_mfe / conservative_risk, 2) if conservative_risk > 0 else 0

        median_mfe = round(bo["max_favorable_excursion"].median(), 2) if bo_count else 0
        p25_mfe = round(bo["max_favorable_excursion"].quantile(0.25), 2) if bo_count else 0
        p75_mfe = round(bo["max_favorable_excursion"].quantile(0.75), 2) if bo_count else 0
        mad_mfe = round((bo["max_favorable_excursion"] - bo["max_favorable_excursion"].median()).abs().median(), 2) if bo_count else 0

        median_dd = round(bo["drawdown_to_mfe"].median(), 2) if bo_count else 0
        p25_dd = round(bo["drawdown_to_mfe"].quantile(0.25), 2) if bo_count else 0
        p75_dd = round(bo["drawdown_to_mfe"].quantile(0.75), 2) if bo_count else 0
        mad_dd = round((bo["drawdown_to_mfe"] - bo["drawdown_to_mfe"].median()).abs().median(), 2) if bo_count else 0

        rows.append({
            "month": month,
            "session": sess,
            "total_ranges": total,
            "breakout_rate": round(bo_count / total * 100, 1) if total else 0,
            "avg_range_size_pips": round(g["range_size_pips"].mean(), 2),
            "avg_mfe_pips": avg_mfe,
            "std_mfe_pips": std_mfe,
            "median_mfe_pips": median_mfe,
            "p25_mfe_pips": p25_mfe,
            "p75_mfe_pips": p75_mfe,
            "mad_mfe_pips": mad_mfe,
            "avg_reward_risk_ratio": round(bo["reward_risk_ratio"].mean(), 2) if bo_count else 0,
            "avg_drawdown_pips": avg_dd,
            "std_drawdown_pips": std_dd,
            "median_drawdown_pips": median_dd,
            "p25_drawdown_pips": p25_dd,
            "p75_drawdown_pips": p75_dd,
            "mad_drawdown_pips": mad_dd,
            "dd_plus_1std": round(conservative_risk, 2),
            "rr_ratio_1std": rr_1std,
            "breakout_up_pct": round(up_count / total * 100, 1) if total else 0,
            "breakout_down_pct": round(down_count / total * 100, 1) if total else 0,
            "rr_p25_p75": round(p25_mfe / p75_dd, 2) if bo_count and p75_dd > 0 else 0,
        })

    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.set_index(["month", "session"])
    return out


def compute_seasonal_offset_matrix(
    results_by_offset: dict[int, list[BreakoutResult]],
    asset: str,
    metric: str = "breakout_rate",
) -> dict[str, pd.DataFrame]:
    """Build month x offset matrices for a given metric, one per session.

    Returns
    -------
    ``{session_name: DataFrame}`` where each DataFrame has months (1-12) as
    rows and offset values as columns, filled with the requested *metric*.
    """
    records: list[dict] = []
    for offset, res_list in sorted(results_by_offset.items()):
        seasonal = compute_seasonal_stats(res_list, asset)
        if seasonal.empty:
            continue
        for (month, sess), row in seasonal.iterrows():
            records.append({
                "offset": offset,
                "month": month,
                "session": sess,
                "value": row[metric],
            })

    if not records:
        return {}

    combined = pd.DataFrame(records)
    out: dict[str, pd.DataFrame] = {}
    for sess, g in combined.groupby("session"):
        pivot = g.pivot_table(index="month", columns="offset", values="value")
        pivot = pivot.sort_index()
        out[sess] = pivot

    return out


DOW_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def compute_dow_stats(
    results: list[BreakoutResult],
    asset: str = "",
) -> pd.DataFrame:
    """Aggregate breakout metrics by day of week (0=Mon..6=Sun) and session.

    Collapses all dates so each weekday has a single row per session.

    Returns
    -------
    DataFrame indexed by (dow, session).
    """
    df = _results_to_df(results, asset)
    if df.empty:
        return pd.DataFrame()

    df["dow"] = pd.to_datetime(df["date"]).dt.dayofweek  # 0=Mon..6=Sun

    rows = []
    for (dow, sess), g in df.groupby(["dow", "session"]):
        total = len(g)
        bo = g[g["breakout_direction"].notna()]
        bo_count = len(bo)
        up_count = len(g[g["breakout_direction"] == "up"])
        down_count = len(g[g["breakout_direction"] == "down"])

        avg_mfe = round(bo["max_favorable_excursion"].mean(), 2) if bo_count else 0
        std_mfe = round(bo["max_favorable_excursion"].std(), 2) if bo_count > 1 else 0
        avg_dd  = round(bo["drawdown_to_mfe"].mean(), 2) if bo_count else 0
        std_dd  = round(bo["drawdown_to_mfe"].std(), 2) if bo_count > 1 else 0
        conservative_risk = avg_dd + std_dd
        rr_1std = round(avg_mfe / conservative_risk, 2) if conservative_risk > 0 else 0

        median_mfe = round(bo["max_favorable_excursion"].median(), 2) if bo_count else 0
        p25_mfe = round(bo["max_favorable_excursion"].quantile(0.25), 2) if bo_count else 0
        p75_mfe = round(bo["max_favorable_excursion"].quantile(0.75), 2) if bo_count else 0
        mad_mfe = round((bo["max_favorable_excursion"] - bo["max_favorable_excursion"].median()).abs().median(), 2) if bo_count else 0

        median_dd = round(bo["drawdown_to_mfe"].median(), 2) if bo_count else 0
        p25_dd = round(bo["drawdown_to_mfe"].quantile(0.25), 2) if bo_count else 0
        p75_dd = round(bo["drawdown_to_mfe"].quantile(0.75), 2) if bo_count else 0
        mad_dd = round((bo["drawdown_to_mfe"] - bo["drawdown_to_mfe"].median()).abs().median(), 2) if bo_count else 0

        rows.append({
            "dow": dow,
            "session": sess,
            "total_ranges": total,
            "breakout_rate": round(bo_count / total * 100, 1) if total else 0,
            "avg_range_size_pips": round(g["range_size_pips"].mean(), 2),
            "avg_mfe_pips": avg_mfe,
            "std_mfe_pips": std_mfe,
            "median_mfe_pips": median_mfe,
            "p25_mfe_pips": p25_mfe,
            "p75_mfe_pips": p75_mfe,
            "mad_mfe_pips": mad_mfe,
            "avg_reward_risk_ratio": round(bo["reward_risk_ratio"].mean(), 2) if bo_count else 0,
            "avg_drawdown_pips": avg_dd,
            "std_drawdown_pips": std_dd,
            "median_drawdown_pips": median_dd,
            "p25_drawdown_pips": p25_dd,
            "p75_drawdown_pips": p75_dd,
            "mad_drawdown_pips": mad_dd,
            "dd_plus_1std": round(conservative_risk, 2),
            "rr_ratio_1std": rr_1std,
            "breakout_up_pct": round(up_count / total * 100, 1) if total else 0,
            "breakout_down_pct": round(down_count / total * 100, 1) if total else 0,
            "rr_p25_p75": round(p25_mfe / p75_dd, 2) if bo_count and p75_dd > 0 else 0,
        })

    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.set_index(["dow", "session"])
    return out


def compute_dow_offset_matrix(
    results_by_offset: dict[int, list[BreakoutResult]],
    asset: str,
    metric: str = "breakout_rate",
) -> dict[str, pd.DataFrame]:
    """Build day-of-week x offset matrices for a given metric, one per session.

    Returns
    -------
    ``{session_name: DataFrame}`` where each DataFrame has dow (0-6) as
    rows and offset values as columns, filled with the requested *metric*.
    """
    records: list[dict] = []
    for offset, res_list in sorted(results_by_offset.items()):
        dow_stats = compute_dow_stats(res_list, asset)
        if dow_stats.empty:
            continue
        for (dow, sess), row in dow_stats.iterrows():
            records.append({
                "offset": offset,
                "dow": dow,
                "session": sess,
                "value": row[metric],
            })

    if not records:
        return {}

    combined = pd.DataFrame(records)
    out: dict[str, pd.DataFrame] = {}
    for sess, g in combined.groupby("session"):
        pivot = g.pivot_table(index="dow", columns="offset", values="value")
        pivot = pivot.sort_index()
        out[sess] = pivot

    return out
