"""Analysis and plotting functions for fixed TP/SL strategy backtest."""

from __future__ import annotations

from datetime import time, timedelta

import matplotlib.pyplot as plt
import mplfinance as mpf
import numpy as np
import pandas as pd

DOW_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ------------------------------------------------------------------ #
#  Computation functions
# ------------------------------------------------------------------ #

def compute_overall_stats(trades_df: pd.DataFrame) -> dict:
    """Total trades, TP%, SL%, timeout%, EV, profit factor, total P&L."""
    n = len(trades_df)
    if n == 0:
        return {}
    tp_count = (trades_df["outcome"] == "tp").sum()
    sl_count = (trades_df["outcome"] == "sl").sum()
    timeout_count = (trades_df["outcome"] == "timeout").sum()

    gross_profit = trades_df.loc[trades_df["pnl_pips"] > 0, "pnl_pips"].sum()
    gross_loss = abs(trades_df.loc[trades_df["pnl_pips"] < 0, "pnl_pips"].sum())

    return {
        "total_trades": n,
        "tp_count": int(tp_count),
        "sl_count": int(sl_count),
        "timeout_count": int(timeout_count),
        "tp_pct": round(tp_count / n * 100, 2),
        "sl_pct": round(sl_count / n * 100, 2),
        "timeout_pct": round(timeout_count / n * 100, 2),
        "win_rate": round(tp_count / n * 100, 2),
        "ev_pips": round(trades_df["pnl_pips"].mean(), 4),
        "total_pnl_pips": round(trades_df["pnl_pips"].sum(), 2),
        "gross_profit": round(gross_profit, 2),
        "gross_loss": round(gross_loss, 2),
        "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss > 0 else float("inf"),
        "avg_win_pips": round(trades_df.loc[trades_df["pnl_pips"] > 0, "pnl_pips"].mean(), 2) if tp_count > 0 else 0,
        "avg_loss_pips": round(trades_df.loc[trades_df["pnl_pips"] < 0, "pnl_pips"].mean(), 2) if sl_count > 0 else 0,
    }


def compute_direction_stats(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Same metrics as overall, split by long/short."""
    rows = []
    for direction in ["long", "short"]:
        sub = trades_df[trades_df["direction"] == direction]
        stats = compute_overall_stats(sub)
        if stats:
            stats["direction"] = direction
            rows.append(stats)
    return pd.DataFrame(rows).set_index("direction") if rows else pd.DataFrame()


def compute_range_size_analysis(trades_df: pd.DataFrame, bin_width: float = 5.0) -> pd.DataFrame:
    """Win rate by range size bins."""
    if trades_df.empty:
        return pd.DataFrame()
    max_range = trades_df["range_size_pips"].max()
    bins = np.arange(0, max_range + bin_width, bin_width)
    trades_df = trades_df.copy()
    trades_df["range_bin"] = pd.cut(trades_df["range_size_pips"], bins=bins, right=False)

    rows = []
    for bin_label, g in trades_df.groupby("range_bin", observed=True):
        n = len(g)
        if n == 0:
            continue
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "range_bin": str(bin_label),
            "count": n,
            "tp_count": int(tp),
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
            "total_pnl": round(g["pnl_pips"].sum(), 2),
            "bin_mid": bin_label.mid,
        })
    return pd.DataFrame(rows)


def compute_time_to_outcome(trades_df: pd.DataFrame) -> dict:
    """Mean/median/P25/P75 duration for TP vs SL vs timeout."""
    result = {}
    for outcome in ["tp", "sl", "timeout"]:
        sub = trades_df[trades_df["outcome"] == outcome]
        if sub.empty:
            result[outcome] = {"count": 0}
            continue
        dur = sub["duration_minutes"]
        result[outcome] = {
            "count": len(sub),
            "mean_minutes": round(dur.mean(), 1),
            "median_minutes": round(dur.median(), 1),
            "p25_minutes": round(dur.quantile(0.25), 1),
            "p75_minutes": round(dur.quantile(0.75), 1),
            "mean_candles": round(sub["duration_candles"].mean(), 1),
            "median_candles": round(sub["duration_candles"].median(), 1),
        }
    return result


def compute_dow_seasonality(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate by day of week."""
    if trades_df.empty:
        return pd.DataFrame()
    rows = []
    for dow, g in trades_df.groupby("dow"):
        n = len(g)
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "dow": int(dow),
            "dow_label": DOW_LABELS[int(dow)],
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
            "total_pnl": round(g["pnl_pips"].sum(), 2),
        })
    return pd.DataFrame(rows)


def compute_monthly_seasonality(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate by month."""
    if trades_df.empty:
        return pd.DataFrame()
    rows = []
    for month, g in trades_df.groupby("month"):
        n = len(g)
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "month": int(month),
            "month_label": MONTH_LABELS[int(month) - 1],
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
            "total_pnl": round(g["pnl_pips"].sum(), 2),
        })
    return pd.DataFrame(rows)


def compute_yearly_stats(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate + P&L by year."""
    if trades_df.empty:
        return pd.DataFrame()
    rows = []
    for year, g in trades_df.groupby("year"):
        n = len(g)
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "year": int(year),
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
            "total_pnl": round(g["pnl_pips"].sum(), 2),
        })
    return pd.DataFrame(rows)


def compute_equity_curve(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Cumulative P&L, peak, drawdown per trade."""
    if trades_df.empty:
        return pd.DataFrame()
    eq = trades_df[["date", "pnl_pips", "outcome"]].copy()
    eq["pnl_pips"] = pd.to_numeric(eq["pnl_pips"], errors="coerce").astype(float)
    eq["cumulative_pnl"] = eq["pnl_pips"].cumsum()
    eq["peak"] = eq["cumulative_pnl"].cummax()
    eq["drawdown"] = eq["cumulative_pnl"] - eq["peak"]
    eq["trade_number"] = range(1, len(eq) + 1)
    return eq


def compute_streaks(trades_df: pd.DataFrame) -> dict:
    """Max/avg consecutive wins and losses."""
    if trades_df.empty:
        return {}
    outcomes = trades_df["won"].values

    win_streaks = []
    loss_streaks = []
    current_streak = 1

    for i in range(1, len(outcomes)):
        if outcomes[i] == outcomes[i - 1]:
            current_streak += 1
        else:
            if outcomes[i - 1]:
                win_streaks.append(current_streak)
            else:
                loss_streaks.append(current_streak)
            current_streak = 1
    # Last streak
    if outcomes[-1]:
        win_streaks.append(current_streak)
    else:
        loss_streaks.append(current_streak)

    return {
        "max_win_streak": max(win_streaks) if win_streaks else 0,
        "avg_win_streak": round(np.mean(win_streaks), 2) if win_streaks else 0,
        "max_loss_streak": max(loss_streaks) if loss_streaks else 0,
        "avg_loss_streak": round(np.mean(loss_streaks), 2) if loss_streaks else 0,
        "win_streaks": win_streaks,
        "loss_streaks": loss_streaks,
    }


def compute_breakout_timing(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate by breakout candle number after range end."""
    if trades_df.empty:
        return pd.DataFrame()
    rows = []
    for cn, g in trades_df.groupby("breakout_candle_number"):
        n = len(g)
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "breakout_candle_number": int(cn),
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
        })
    return pd.DataFrame(rows)


def compute_gap_analysis(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate by gap ratio (distance from breakout candle open to range boundary)."""
    if trades_df.empty:
        return pd.DataFrame()

    tdf = trades_df.copy()
    # Gap = distance from breakout candle open to entry (range boundary)
    tdf["gap_pips"] = abs(tdf["breakout_candle_open"] - tdf["entry_price"]) * 10000
    tdf["gap_ratio"] = tdf["gap_pips"] / tdf["range_size_pips"].replace(0, np.nan)
    tdf = tdf.dropna(subset=["gap_ratio"])

    bins = [0, 0.1, 0.25, 0.5, 1.0, float("inf")]
    labels = ["0-10%", "10-25%", "25-50%", "50-100%", ">100%"]
    tdf["gap_bin"] = pd.cut(tdf["gap_ratio"], bins=bins, labels=labels, right=False)

    rows = []
    for gap_bin, g in tdf.groupby("gap_bin", observed=True):
        n = len(g)
        if n == 0:
            continue
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "gap_bin": str(gap_bin),
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
        })
    return pd.DataFrame(rows)


def compute_tp_feasibility(trades_df: pd.DataFrame) -> pd.DataFrame:
    """Win rate by TP-as-%-of-range (helps understand range size filter)."""
    if trades_df.empty:
        return pd.DataFrame()
    tdf = trades_df.copy()
    tdf["tp_pct_of_range"] = (tdf["tp_pips"] / tdf["range_size_pips"].replace(0, np.nan)) * 100
    tdf = tdf.dropna(subset=["tp_pct_of_range"])

    bins = [0, 25, 50, 75, 100, 150, 200, float("inf")]
    labels = ["0-25%", "25-50%", "50-75%", "75-100%", "100-150%", "150-200%", ">200%"]
    tdf["tp_range_bin"] = pd.cut(tdf["tp_pct_of_range"], bins=bins, labels=labels, right=False)

    rows = []
    for bin_label, g in tdf.groupby("tp_range_bin", observed=True):
        n = len(g)
        if n == 0:
            continue
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "tp_range_bin": str(bin_label),
            "count": n,
            "win_rate": round(tp / n * 100, 2),
            "avg_pnl": round(g["pnl_pips"].mean(), 4),
            "total_pnl": round(g["pnl_pips"].sum(), 2),
        })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ #
#  Plotting functions
# ------------------------------------------------------------------ #

def plot_outcome_pie(trades_df: pd.DataFrame) -> plt.Figure:
    """Pie chart: TP/SL/timeout split."""
    counts = trades_df["outcome"].value_counts()
    labels = [f"{o.upper()} ({counts[o]})" for o in counts.index]
    colors_map = {"tp": "#2ecc71", "sl": "#e74c3c", "timeout": "#95a5a6"}
    colors = [colors_map.get(o, "gray") for o in counts.index]

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        counts.values, labels=labels, colors=colors, autopct="%1.1f%%",
        startangle=90, textprops={"fontsize": 12}
    )
    for at in autotexts:
        at.set_fontweight("bold")
    ax.set_title("Trade Outcome Distribution", fontsize=14)
    return fig


def plot_equity_curve(eq_df: pd.DataFrame) -> plt.Figure:
    """Dual subplot: cumulative P&L + drawdown."""
    x = np.asarray(eq_df["trade_number"], dtype=float)
    y = np.asarray(eq_df["cumulative_pnl"], dtype=float)
    dd = np.asarray(eq_df["drawdown"], dtype=float)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True,
                                    gridspec_kw={"height_ratios": [3, 1]})

    ax1.plot(x, y, color="royalblue", linewidth=1.2)
    ax1.fill_between(x, 0, y, where=y >= 0, alpha=0.15, color="green")
    ax1.fill_between(x, 0, y, where=y < 0, alpha=0.15, color="red")
    ax1.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    ax1.set_ylabel("Cumulative P&L (pips)")
    ax1.set_title("Equity Curve", fontsize=14)
    ax1.grid(True, alpha=0.3)

    ax2.fill_between(x, dd, 0, color="red", alpha=0.4)
    ax2.plot(x, dd, color="darkred", linewidth=0.8)
    ax2.set_ylabel("Drawdown (pips)")
    ax2.set_xlabel("Trade Number")
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    return fig


def plot_range_size_win_rate(range_df: pd.DataFrame) -> plt.Figure:
    """Bars: win rate by range bin + count overlay."""
    if range_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    fig, ax1 = plt.subplots(figsize=(14, 6))
    x = np.arange(len(range_df))

    bars = ax1.bar(x, range_df["win_rate"], color="steelblue", alpha=0.8, edgecolor="black", linewidth=0.5)
    ax1.axhline(50, color="gray", linestyle="--", linewidth=1, alpha=0.6)
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xlabel("Range Size (pips)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(range_df["range_bin"], rotation=45, ha="right", fontsize=8)
    ax1.set_title("Win Rate by Range Size", fontsize=14)

    # Count overlay
    ax2 = ax1.twinx()
    ax2.plot(x, range_df["count"], "D-", color="orange", markersize=5, linewidth=1.5, label="Trade Count")
    ax2.set_ylabel("Trade Count", color="orange")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return fig


def plot_time_to_outcome(trades_df: pd.DataFrame) -> plt.Figure:
    """Overlapping histograms: time-to-TP vs time-to-SL."""
    tp_dur = trades_df.loc[trades_df["outcome"] == "tp", "duration_minutes"]
    sl_dur = trades_df.loc[trades_df["outcome"] == "sl", "duration_minutes"]

    fig, ax = plt.subplots(figsize=(12, 6))

    max_dur = max(tp_dur.max() if len(tp_dur) else 0, sl_dur.max() if len(sl_dur) else 0)
    bins = np.linspace(0, min(max_dur, 480), 50)

    if len(tp_dur):
        ax.hist(tp_dur, bins=bins, color="green", alpha=0.5, label=f"TP (n={len(tp_dur)}, med={tp_dur.median():.0f}min)", edgecolor="darkgreen", linewidth=0.5)
    if len(sl_dur):
        ax.hist(sl_dur, bins=bins, color="red", alpha=0.5, label=f"SL (n={len(sl_dur)}, med={sl_dur.median():.0f}min)", edgecolor="darkred", linewidth=0.5)

    ax.set_xlabel("Duration (minutes)")
    ax.set_ylabel("Frequency")
    ax.set_title("Time to Outcome: TP vs SL", fontsize=14)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_dow_win_rate(dow_df: pd.DataFrame) -> plt.Figure:
    """Bars: win rate by DOW + count overlay."""
    if dow_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    fig, ax1 = plt.subplots(figsize=(10, 6))
    x = np.arange(len(dow_df))

    ax1.bar(x, dow_df["win_rate"], color="teal", alpha=0.8, edgecolor="black", linewidth=0.5)
    ax1.axhline(50, color="gray", linestyle="--", linewidth=1, alpha=0.6)
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xlabel("Day of Week")
    ax1.set_xticks(x)
    ax1.set_xticklabels(dow_df["dow_label"])
    ax1.set_title("Win Rate by Day of Week", fontsize=14)

    ax2 = ax1.twinx()
    ax2.plot(x, dow_df["count"], "D-", color="orange", markersize=5, linewidth=1.5, label="Trade Count")
    ax2.set_ylabel("Trade Count", color="orange")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return fig


def plot_monthly_win_rate(monthly_df: pd.DataFrame) -> plt.Figure:
    """Bars: win rate by month + count overlay."""
    if monthly_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    fig, ax1 = plt.subplots(figsize=(12, 6))
    x = np.arange(len(monthly_df))

    ax1.bar(x, monthly_df["win_rate"], color="mediumpurple", alpha=0.8, edgecolor="black", linewidth=0.5)
    ax1.axhline(50, color="gray", linestyle="--", linewidth=1, alpha=0.6)
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xlabel("Month")
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly_df["month_label"])
    ax1.set_title("Win Rate by Month", fontsize=14)

    ax2 = ax1.twinx()
    ax2.plot(x, monthly_df["count"], "D-", color="orange", markersize=5, linewidth=1.5, label="Trade Count")
    ax2.set_ylabel("Trade Count", color="orange")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return fig


def plot_yearly_consistency(yearly_df: pd.DataFrame) -> plt.Figure:
    """Bars: yearly win rate + P&L line on twin axis."""
    if yearly_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    fig, ax1 = plt.subplots(figsize=(12, 6))
    x = np.arange(len(yearly_df))

    ax1.bar(x, yearly_df["win_rate"], color="cornflowerblue", alpha=0.8, edgecolor="black", linewidth=0.5)
    ax1.axhline(50, color="gray", linestyle="--", linewidth=1, alpha=0.6)
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xlabel("Year")
    ax1.set_xticks(x)
    ax1.set_xticklabels(yearly_df["year"].astype(str), rotation=45, ha="right")
    ax1.set_title("Year-over-Year Consistency", fontsize=14)

    ax2 = ax1.twinx()
    ax2.plot(x, yearly_df["total_pnl"], "o-", color="green", linewidth=2, markersize=5, label="Total P&L (pips)")
    ax2.axhline(0, color="red", linestyle=":", linewidth=1)
    ax2.set_ylabel("Total P&L (pips)", color="green")
    ax2.legend(loc="upper left")

    fig.tight_layout()
    return fig


def plot_streak_distribution(streaks: dict) -> plt.Figure:
    """Side-by-side bars: win streaks vs loss streaks."""
    win_s = streaks.get("win_streaks", [])
    loss_s = streaks.get("loss_streaks", [])

    if not win_s and not loss_s:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    max_streak = max(max(win_s) if win_s else 0, max(loss_s) if loss_s else 0)
    bins = np.arange(1, max_streak + 2) - 0.5

    fig, ax = plt.subplots(figsize=(10, 6))

    if win_s:
        ax.hist(win_s, bins=bins, color="green", alpha=0.6, label=f"Win Streaks (max={max(win_s)})", edgecolor="darkgreen")
    if loss_s:
        ax.hist(loss_s, bins=bins, color="red", alpha=0.6, label=f"Loss Streaks (max={max(loss_s)})", edgecolor="darkred")

    ax.set_xlabel("Streak Length")
    ax.set_ylabel("Frequency")
    ax.set_title("Consecutive Win/Loss Streak Distribution", fontsize=14)
    ax.legend(fontsize=11)
    ax.set_xticks(range(1, int(max_streak) + 1))
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    return fig


def plot_breakout_timing_win_rate(timing_df: pd.DataFrame) -> plt.Figure:
    """Bars: win rate by breakout candle number."""
    if timing_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    # Limit to first 20 candles for readability
    timing_df = timing_df[timing_df["breakout_candle_number"] <= 20].copy()

    fig, ax1 = plt.subplots(figsize=(12, 6))
    x = np.arange(len(timing_df))

    ax1.bar(x, timing_df["win_rate"], color="darkorange", alpha=0.8, edgecolor="black", linewidth=0.5)
    ax1.axhline(50, color="gray", linestyle="--", linewidth=1, alpha=0.6)
    ax1.set_ylabel("Win Rate (%)")
    ax1.set_xlabel("Breakout Candle # (after range end)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(timing_df["breakout_candle_number"].astype(str))
    ax1.set_title("Win Rate by Breakout Timing", fontsize=14)

    ax2 = ax1.twinx()
    ax2.plot(x, timing_df["count"], "D-", color="royalblue", markersize=5, linewidth=1.5, label="Trade Count")
    ax2.set_ylabel("Trade Count", color="royalblue")
    ax2.legend(loc="upper right")

    fig.tight_layout()
    return fig


def plot_range_size_heatmap(trades_df: pd.DataFrame, bin_width: float = 5.0) -> plt.Figure:
    """Heatmap: range size x direction -> win rate."""
    if trades_df.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    tdf = trades_df.copy()
    max_range = tdf["range_size_pips"].max()
    bins = np.arange(0, max_range + bin_width, bin_width)
    tdf["range_bin"] = pd.cut(tdf["range_size_pips"], bins=bins, right=False)

    # Build pivot
    rows = []
    for (rb, direction), g in tdf.groupby(["range_bin", "direction"], observed=True):
        n = len(g)
        if n < 3:
            continue
        tp = (g["outcome"] == "tp").sum()
        rows.append({
            "range_bin": str(rb),
            "direction": direction,
            "win_rate": round(tp / n * 100, 1),
            "count": n,
        })

    if not rows:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Insufficient data", transform=ax.transAxes, ha="center")
        return fig

    pivot_df = pd.DataFrame(rows)
    pivot = pivot_df.pivot(index="range_bin", columns="direction", values="win_rate")
    count_pivot = pivot_df.pivot(index="range_bin", columns="direction", values="count")

    fig, ax = plt.subplots(figsize=(8, max(6, len(pivot) * 0.5)))
    im = ax.imshow(pivot.values, cmap="RdYlGn", aspect="auto", vmin=30, vmax=70)

    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels([c.title() for c in pivot.columns])
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels(pivot.index, fontsize=7)

    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.iloc[i, j]
            cnt = count_pivot.iloc[i, j]
            if not np.isnan(val):
                ax.text(j, i, f"{val:.0f}%\n(n={int(cnt)})", ha="center", va="center",
                        fontsize=8, fontweight="bold",
                        color="white" if val < 40 or val > 60 else "black")

    ax.set_title("Win Rate: Range Size x Direction", fontsize=14)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Win Rate %")
    fig.tight_layout()
    return fig


# ------------------------------------------------------------------ #
#  Individual trade visualizer
# ------------------------------------------------------------------ #

def _parse_time(time_str: str) -> time:
    parts = time_str.split(":")
    return time(int(parts[0]), int(parts[1]))


def plot_trade(df: pd.DataFrame, trade_row: pd.Series, config: dict) -> plt.Figure:
    """Candlestick chart for a single trade showing entry, TP, SL, and range zone.

    Parameters
    ----------
    df : Full OHLC DataFrame with DatetimeIndex (UTC).
    trade_row : A row from trades_df (output of trades_to_dataframe).
    config : Parsed settings.yaml dict.

    Returns
    -------
    matplotlib Figure.
    """
    sessions_cfg = config["sessions"]
    sess_key = trade_row["session"]
    sess_cfg = sessions_cfg[sess_key]
    next_sess_key = sess_cfg["next_session"]

    open_t = _parse_time(sess_cfg["open_utc"])
    next_open_t = _parse_time(sessions_cfg[next_sess_key]["open_utc"])

    trading_date = pd.Timestamp(trade_row["date"], tz="UTC")

    # Reconstruct session open timestamp from trading date
    # Sydney (>= 22:00) uses previous calendar day for its UTC open
    if open_t >= time(22, 0):
        cal_date = trading_date - timedelta(days=1)
    else:
        cal_date = trading_date

    sess_open = cal_date + timedelta(hours=open_t.hour, minutes=open_t.minute)

    # Session end = next session open
    sess_end = cal_date + timedelta(hours=next_open_t.hour, minutes=next_open_t.minute)
    if next_open_t <= open_t:
        sess_end += timedelta(days=1)

    # Range end
    offset = timedelta(minutes=config["range"]["offset_minutes"])
    duration = timedelta(minutes=config["range"]["duration_minutes"])
    range_end = sess_open + offset + duration

    # Slice candles for the full session window
    idx = df.index
    i = idx.searchsorted(sess_open, side="left")
    j = idx.searchsorted(sess_end, side="left")
    session_candles = df.iloc[i:j].copy()

    if session_candles.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No candle data for this session", transform=ax.transAxes, ha="center")
        return fig

    # mplfinance needs a non-tz DatetimeIndex for some backends
    session_candles.index = session_candles.index.tz_localize(None)

    range_end_naive = range_end.tz_localize(None) if range_end.tzinfo else range_end

    # --- Build addplot lines and markers ---
    n = len(session_candles)
    entry_price = trade_row["entry_price"]
    tp_price = trade_row["tp_price"]
    sl_price = trade_row["sl_price"]
    range_high = trade_row["range_high"]
    range_low = trade_row["range_low"]

    entry_time = trade_row["entry_time"]
    exit_time = trade_row["exit_time"]
    if hasattr(entry_time, "tz_localize"):
        entry_time_naive = entry_time.tz_localize(None)
    else:
        entry_time_naive = entry_time.replace(tzinfo=None)
    if hasattr(exit_time, "tz_localize"):
        exit_time_naive = exit_time.tz_localize(None)
    else:
        exit_time_naive = exit_time.replace(tzinfo=None)

    # Entry marker: triangle up (long) or down (short)
    entry_markers = pd.Series(np.nan, index=session_candles.index)
    # Find closest candle to entry_time
    entry_idx = session_candles.index.searchsorted(entry_time_naive, side="left")
    if entry_idx >= n:
        entry_idx = n - 1
    entry_markers.iloc[entry_idx] = entry_price

    # Exit marker
    exit_markers = pd.Series(np.nan, index=session_candles.index)
    exit_idx = session_candles.index.searchsorted(exit_time_naive, side="left")
    if exit_idx >= n:
        exit_idx = n - 1
    exit_markers.iloc[exit_idx] = trade_row["exit_price"]

    direction = trade_row["direction"]
    outcome = trade_row["outcome"]

    entry_marker_char = "^" if direction == "long" else "v"
    entry_color = "blue"

    if outcome == "tp":
        exit_marker_char = "*"
        exit_color = "#2ecc71"
    elif outcome == "sl":
        exit_marker_char = "X"
        exit_color = "#e74c3c"
    else:
        exit_marker_char = "s"
        exit_color = "gray"

    addplots = [
        # Entry marker
        mpf.make_addplot(entry_markers, type="scatter", marker=entry_marker_char,
                         markersize=120, color=entry_color),
        # Exit marker
        mpf.make_addplot(exit_markers, type="scatter", marker=exit_marker_char,
                         markersize=120, color=exit_color),
    ]

    # --- Horizontal lines via hlines ---
    hlines_dict = dict(
        hlines=[entry_price, tp_price, sl_price],
        colors=["blue", "#2ecc71", "#e74c3c"],
        linestyle=["-", "--", "--"],
        linewidths=[1.2, 1.0, 1.0],
    )

    # --- Vertical line at range end + fill for range zone ---
    vlines_dict = dict(
        vlines=[range_end_naive],
        colors=["steelblue"],
        linestyle=["dotted"],
        linewidths=[1.5],
    )

    # --- Fill between for TP/SL zones and range zone ---
    # Range zone (gold shading)
    fill = dict(
        y1=range_low,
        y2=range_high,
        alpha=0.15,
        color="gold",
    )

    # Title
    sess_name = sess_cfg["name"]
    date_str = trade_row["date"]
    dir_label = direction.upper()
    outcome_label = f"{'TP WIN' if outcome == 'tp' else 'SL LOSS' if outcome == 'sl' else 'TIMEOUT'}"
    pnl = trade_row["pnl_pips"]
    pnl_sign = "+" if pnl > 0 else ""
    range_size = trade_row["range_size_pips"]
    title = f"{sess_name} | {date_str} | {dir_label} | {outcome_label} | P&L: {pnl_sign}{pnl:.1f} pips | Range: {range_size:.1f} pips"

    # Custom style
    mc = mpf.make_marketcolors(up="green", down="red", edge="inherit",
                               wick="inherit", volume="in")
    style = mpf.make_mpf_style(marketcolors=mc, gridstyle=":", gridcolor="lightgray")

    fig, axes = mpf.plot(
        session_candles,
        type="candle",
        style=style,
        title=title,
        addplot=addplots,
        hlines=hlines_dict,
        vlines=vlines_dict,
        fill_between=fill,
        figsize=(16, 8),
        returnfig=True,
    )

    # Add TP/SL zone shading and legend on the main axis
    ax = axes[0]

    # TP zone shading (entry to TP)
    tp_lo = min(entry_price, tp_price)
    tp_hi = max(entry_price, tp_price)
    ax.axhspan(tp_lo, tp_hi, alpha=0.08, color="green", zorder=0)

    # SL zone shading (entry to SL)
    sl_lo = min(entry_price, sl_price)
    sl_hi = max(entry_price, sl_price)
    ax.axhspan(sl_lo, sl_hi, alpha=0.08, color="red", zorder=0)

    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color="blue", linewidth=1.2, label="Entry"),
        Line2D([0], [0], color="#2ecc71", linewidth=1.0, linestyle="--", label="TP"),
        Line2D([0], [0], color="#e74c3c", linewidth=1.0, linestyle="--", label="SL"),
        Line2D([0], [0], color="gold", linewidth=4, alpha=0.4, label="Range Zone"),
        Line2D([0], [0], color="steelblue", linewidth=1.5, linestyle=":", label="Range End"),
    ]
    ax.legend(handles=legend_elements, loc="upper left", fontsize=9, framealpha=0.8)

    return fig
