"""Visualization functions for range breakout analysis."""

from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import mplfinance as mpf
import numpy as np
import pandas as pd

from .breakout_analyzer import BreakoutResult

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

DOW_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def plot_single_range(
    df: pd.DataFrame,
    breakout_result: BreakoutResult,
    config: dict,
    show_candles: bool = True,
) -> plt.Figure:
    """Plot a single range with candlesticks, range levels, and breakout marker.

    Shows candles from range_start to session_end, with:
    - Horizontal lines for range_high (green) and range_low (red)
    - Shaded range zone
    - Vertical line at range_end
    - Breakout marker arrow
    - Session end vertical line
    """
    sr = breakout_result.session_range
    candles = df[
        (df.index >= sr.range_start_time) & (df.index <= sr.session_end_time)
    ].copy()

    if candles.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data available", transform=ax.transAxes, ha="center")
        return fig

    # Build mplfinance addplots and style
    range_high = sr.range_high
    range_low = sr.range_low

    # Create figure with mplfinance
    hlines = dict(
        hlines=[range_high, range_low],
        colors=["green", "red"],
        linestyle="--",
        linewidths=1.2,
    )

    # Vertical lines
    vlines_times = [sr.range_end_time]
    vlines_colors = ["blue"]
    if sr.session_end_time <= candles.index.max():
        vlines_times.append(sr.session_end_time)
        vlines_colors.append("gray")

    vlines = dict(vlines=vlines_times, colors=vlines_colors, linestyle=":", linewidths=1)

    # Fill between for range zone
    fill = dict(
        y1=range_low,
        y2=range_high,
        alpha=0.12,
        color="gold",
    )

    title_parts = [
        f"{sr.session.title()} | {sr.date}",
        f"Range: {sr.range_size_pips} pips",
    ]
    if breakout_result.breakout_direction:
        title_parts.append(
            f"BO: {breakout_result.breakout_direction.upper()} "
            f"| MFE: {breakout_result.max_favorable_excursion} pips "
            f"| Net: {breakout_result.net_movement_pips} pips"
        )
    else:
        title_parts.append("No Breakout")

    mc = mpf.make_marketcolors(up="green", down="red", edge="inherit", wick="inherit")
    style = mpf.make_mpf_style(marketcolors=mc, gridstyle=":", y_on_right=False)

    fig, axes = mpf.plot(
        candles,
        type="candle" if show_candles else "line",
        style=style,
        hlines=hlines,
        vlines=vlines,
        fill_between=fill,
        title="\n".join(title_parts),
        figsize=(14, 7),
        returnfig=True,
    )

    # Add breakout marker
    if breakout_result.breakout_time is not None and breakout_result.breakout_price is not None:
        ax = axes[0]
        bo_time = breakout_result.breakout_time
        bo_price = breakout_result.breakout_price
        color = "green" if breakout_result.breakout_direction == "up" else "red"
        marker = "^" if breakout_result.breakout_direction == "up" else "v"

        if bo_time in candles.index:
            x_pos = candles.index.get_loc(bo_time)
            ax.annotate(
                f"BO {breakout_result.breakout_direction.upper()}",
                xy=(x_pos, bo_price),
                xytext=(x_pos + 2, bo_price + (range_high - range_low) * 0.3 *
                        (1 if breakout_result.breakout_direction == "up" else -1)),
                fontsize=9,
                color=color,
                fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=color, lw=1.5),
            )

    try:
        fig.tight_layout()
    except UserWarning:
        pass
    return fig


def plot_session_stats(stats: pd.DataFrame, asset: str) -> plt.Figure:
    """Bar chart of breakout percentages per session with avg favorable excursion line.

    Parameters
    ----------
    stats : Output of compute_session_stats, indexed by (asset, session).
    asset : Asset to plot.
    """
    if asset not in stats.index.get_level_values("asset"):
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, f"No data for {asset}", transform=ax.transAxes, ha="center")
        return fig

    data = stats.loc[asset].copy()
    sessions = data.index.tolist()
    x = np.arange(len(sessions))
    width = 0.35

    fig, ax1 = plt.subplots(figsize=(10, 6))

    bars_up = ax1.bar(x - width / 2, data["breakout_up_pct"], width,
                      label="Breakout UP %", color="green", alpha=0.7)
    bars_down = ax1.bar(x + width / 2, data["breakout_down_pct"], width,
                        label="Breakout DOWN %", color="red", alpha=0.7)

    ax1.set_xlabel("Session")
    ax1.set_ylabel("Breakout %")
    ax1.set_xticks(x)
    ax1.set_xticklabels([s.title() for s in sessions])
    ax1.legend(loc="upper left")
    ax1.set_ylim(0, 100)

    # Overlay line for avg favorable excursion
    ax2 = ax1.twinx()
    avg_fav = (data["avg_favorable_excursion_up"] + data["avg_favorable_excursion_down"]) / 2
    ax2.plot(x, avg_fav, "o-", color="blue", linewidth=2, label="Avg Favorable (pips)")
    ax2.set_ylabel("Avg Favorable Excursion (pips)", color="blue")
    ax2.legend(loc="upper right")

    ax1.set_title(f"{asset} — Breakout Statistics by Session")
    fig.tight_layout()
    return fig


def plot_distribution(
    results: list[BreakoutResult],
    asset: str,
    session: str,
) -> plt.Figure:
    """Histogram of post-breakout favorable excursion, split by direction."""
    up_vals = [
        r.max_favorable_excursion for r in results
        if r.session_range.session == session and r.breakout_direction == "up"
    ]
    down_vals = [
        r.max_favorable_excursion for r in results
        if r.session_range.session == session and r.breakout_direction == "down"
    ]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)

    if up_vals:
        axes[0].hist(up_vals, bins=20, color="green", alpha=0.7, edgecolor="black")
        axes[0].axvline(np.mean(up_vals), color="darkgreen", linestyle="--",
                        label=f"Mean: {np.mean(up_vals):.1f}")
        axes[0].legend()
    axes[0].set_title(f"Breakout UP — {session.title()}")
    axes[0].set_xlabel("Max Favorable Excursion (pips)")
    axes[0].set_ylabel("Frequency")

    if down_vals:
        axes[1].hist(down_vals, bins=20, color="red", alpha=0.7, edgecolor="black")
        axes[1].axvline(np.mean(down_vals), color="darkred", linestyle="--",
                        label=f"Mean: {np.mean(down_vals):.1f}")
        axes[1].legend()
    axes[1].set_title(f"Breakout DOWN — {session.title()}")
    axes[1].set_xlabel("Max Favorable Excursion (pips)")

    fig.suptitle(f"{asset} — {session.title()} Distribution", fontsize=13, y=1.02)
    fig.tight_layout()
    return fig


def plot_heatmap(stats: pd.DataFrame, metric: str = "best_session_score") -> plt.Figure:
    """Heatmap with sessions as columns and assets as rows.

    Parameters
    ----------
    stats : Output of compute_session_stats.
    metric : Column to use as color value.
    """
    if stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    pivot = stats[metric].unstack(level="session")

    fig, ax = plt.subplots(figsize=(10, max(4, len(pivot) * 1.2)))
    im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels([c.title() for c in pivot.columns])
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels(pivot.index)

    # Annotate cells
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center",
                    color="white" if val > pivot.values.max() * 0.6 else "black",
                    fontsize=11)

    ax.set_title(f"Heatmap — {metric.replace('_', ' ').title()}")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    return fig


def plot_mfe_vs_drawdown(
    results: list[BreakoutResult],
    asset: str,
    session: str,
) -> plt.Figure:
    """Scatter plot of drawdown_to_mfe (X) vs max_favorable_excursion (Y).

    Color by direction, with diagonal reference lines at ratio=1, 2, 3
    and annotated zones.
    """
    filtered = [
        r for r in results
        if r.session_range.session == session and r.breakout_direction is not None
    ]

    up_dd = [r.drawdown_to_mfe for r in filtered if r.breakout_direction == "up"]
    up_mfe = [r.max_favorable_excursion for r in filtered if r.breakout_direction == "up"]
    down_dd = [r.drawdown_to_mfe for r in filtered if r.breakout_direction == "down"]
    down_mfe = [r.max_favorable_excursion for r in filtered if r.breakout_direction == "down"]

    fig, ax = plt.subplots(figsize=(10, 8))

    if up_dd:
        ax.scatter(up_dd, up_mfe, c="green", alpha=0.6, label="UP", edgecolors="darkgreen", s=40)
    if down_dd:
        ax.scatter(down_dd, down_mfe, c="red", alpha=0.6, label="DOWN", edgecolors="darkred", s=40)

    # Reference lines for ratio = 1, 2, 3
    all_dd = up_dd + down_dd
    all_mfe = up_mfe + down_mfe
    if all_dd and all_mfe:
        max_val = max(max(all_dd), max(all_mfe)) * 1.1
    else:
        max_val = 50
    line_x = np.linspace(0, max_val, 100)

    for ratio, ls, label in [(1, "--", "1:1"), (2, "-.", "2:1"), (3, ":", "3:1")]:
        ax.plot(line_x, line_x * ratio, ls, color="gray", alpha=0.5, label=f"Ratio {label}")

    # Zone annotations
    if max_val > 10:
        ax.text(max_val * 0.7, max_val * 0.15, "Poor\n(<1:1)", fontsize=10, color="red", alpha=0.5, ha="center")
        ax.text(max_val * 0.4, max_val * 0.55, "Marginal\n(1-2:1)", fontsize=10, color="orange", alpha=0.5, ha="center")
        ax.text(max_val * 0.2, max_val * 0.55, "Good\n(2-3:1)", fontsize=10, color="blue", alpha=0.5, ha="center")
        ax.text(max_val * 0.08, max_val * 0.55, "Excellent\n(>3:1)", fontsize=10, color="green", alpha=0.5, ha="center")

    ax.set_xlabel("Drawdown to MFE (pips)")
    ax.set_ylabel("Max Favorable Excursion (pips)")
    ax.set_title(f"{asset} — {session.title()} | MFE vs Drawdown-to-MFE")
    ax.legend(loc="upper left")
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    return fig


def plot_reward_risk_by_session(stats: pd.DataFrame, asset: str) -> plt.Figure:
    """Grouped bar chart of avg reward/risk ratio by session (UP vs DOWN).

    Parameters
    ----------
    stats : Output of compute_session_stats, indexed by (asset, session).
    asset : Asset to plot.
    """
    if asset not in stats.index.get_level_values("asset"):
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, f"No data for {asset}", transform=ax.transAxes, ha="center")
        return fig

    data = stats.loc[asset].copy()
    sessions = data.index.tolist()
    x = np.arange(len(sessions))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(x - width / 2, data["avg_reward_risk_ratio_up"], width,
           label="Avg RR Ratio UP", color="green", alpha=0.7)
    ax.bar(x + width / 2, data["avg_reward_risk_ratio_down"], width,
           label="Avg RR Ratio DOWN", color="red", alpha=0.7)

    ax.axhline(y=1, color="gray", linestyle="--", alpha=0.6, label="Ratio = 1")
    ax.axhline(y=2, color="gray", linestyle=":", alpha=0.6, label="Ratio = 2")

    ax.set_xlabel("Session")
    ax.set_ylabel("Avg Reward/Risk Ratio")
    ax.set_xticks(x)
    ax.set_xticklabels([s.title() for s in sessions])
    ax.legend()
    ax.set_title(f"{asset} — Avg Reward/Risk Ratio by Session")
    fig.tight_layout()
    return fig


def plot_reward_risk_classification(
    classification_df: pd.DataFrame, asset: str
) -> plt.Figure:
    """Stacked bar chart showing proportion of each R:R tier per session.

    Parameters
    ----------
    classification_df : Output of classify_reward_risk.
    asset : Asset to plot.
    """
    cdf = classification_df[classification_df["asset"] == asset].copy()
    if cdf.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, f"No data for {asset}", transform=ax.transAxes, ha="center")
        return fig

    pivot = cdf.pivot_table(index="session", columns="classification", values="pct", fill_value=0)
    # Reorder columns
    tier_order = ["Excellent", "Good", "Marginal", "Poor"]
    pivot = pivot.reindex(columns=[c for c in tier_order if c in pivot.columns], fill_value=0)

    colors = {"Excellent": "green", "Good": "royalblue", "Marginal": "orange", "Poor": "red"}

    fig, ax = plt.subplots(figsize=(10, 6))
    bottom = np.zeros(len(pivot))

    for tier in pivot.columns:
        vals = pivot[tier].values
        ax.bar(
            [s.title() for s in pivot.index],
            vals, bottom=bottom,
            label=tier, color=colors.get(tier, "gray"), alpha=0.8,
        )
        bottom += vals

    ax.set_xlabel("Session")
    ax.set_ylabel("Percentage of Breakouts")
    ax.set_title(f"{asset} — Reward/Risk Classification by Session")
    ax.legend(loc="upper right")
    ax.set_ylim(0, 105)
    fig.tight_layout()
    return fig


# ------------------------------------------------------------------ #
#  Multi-asset / offset comparison plots
# ------------------------------------------------------------------ #

def plot_offset_comparison(
    offset_stats: pd.DataFrame,
    asset: str,
    metric: str = "breakout_rate",
) -> plt.Figure:
    """Grouped bar chart: sessions on X-axis, one bar per offset.

    Parameters
    ----------
    offset_stats : Output of ``compute_offset_comparison``, indexed by
        (offset, session).
    asset : Used only for the title.
    metric : Column to plot.
    """
    if offset_stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    offsets = sorted(offset_stats.index.get_level_values("offset").unique())
    sessions = sorted(offset_stats.index.get_level_values("session").unique())
    n_offsets = len(offsets)
    x = np.arange(len(sessions))
    total_width = 0.75
    bar_width = total_width / n_offsets
    cmap = plt.cm.viridis(np.linspace(0.15, 0.85, n_offsets))

    fig, ax = plt.subplots(figsize=(10, 6))
    for i, off in enumerate(offsets):
        vals = []
        for sess in sessions:
            if (off, sess) in offset_stats.index:
                vals.append(offset_stats.loc[(off, sess), metric])
            else:
                vals.append(0)
        pos = x - total_width / 2 + bar_width * (i + 0.5)
        ax.bar(pos, vals, bar_width, label=f"{off} min", color=cmap[i], alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels([s.title() for s in sessions])
    ax.set_ylabel(metric.replace("_", " ").title())
    ax.set_title(f"{asset} — {metric.replace('_', ' ').title()} by Session & Offset")
    ax.legend(title="Offset")
    fig.tight_layout()
    return fig


def plot_offset_line_comparison(
    offset_stats: pd.DataFrame,
    asset: str,
) -> plt.Figure:
    """5x2 grid of line charts: X = offsets, one line per session.

    Subplots: breakout_rate, avg_mfe_pips, std_mfe_pips, avg_drawdown_pips,
    dd_plus_1std, avg_reward_risk_ratio, rr_ratio_1std,
    avg_range_size_pips, avg_net_movement_pips.
    """
    metrics = ["breakout_rate", "avg_mfe_pips", "std_mfe_pips",
               "median_mfe_pips", "p25_mfe_pips",
               "avg_drawdown_pips", "dd_plus_1std",
               "median_drawdown_pips", "p75_drawdown_pips",
               "avg_reward_risk_ratio", "rr_ratio_1std", "rr_p25_p75",
               "avg_range_size_pips", "avg_net_movement_pips"]
    titles = ["Breakout Rate (%)", "Avg MFE (pips)", "Std MFE (pips)",
              "Median MFE (pips)", "P25 MFE (pips)",
              "Avg Drawdown (pips)", "Drawdown + 1 Std (pips)",
              "Median Drawdown (pips)", "P75 Drawdown (pips)",
              "Avg Reward/Risk Ratio", "R:R Conservative (1-std)", "R:R P25 MFE / P75 DD",
              "Avg Range Size (pips)", "Avg Net Movement (pips)"]

    offsets = sorted(offset_stats.index.get_level_values("offset").unique())
    sessions = sorted(offset_stats.index.get_level_values("session").unique())
    colors = {"sydney": "purple", "asia": "orange", "london": "royalblue", "new_york": "green"}

    fig, axes = plt.subplots(7, 2, figsize=(13, 29))
    axes = axes.flatten()

    for ax, metric, title in zip(axes, metrics, titles):
        for sess in sessions:
            vals = []
            for off in offsets:
                if (off, sess) in offset_stats.index:
                    vals.append(offset_stats.loc[(off, sess), metric])
                else:
                    vals.append(np.nan)
            ax.plot(offsets, vals, "o-", label=sess.title(),
                    color=colors.get(sess, "gray"), linewidth=2, markersize=5)
        ax.set_xlabel("Offset (min)")
        ax.set_ylabel(title)
        ax.set_title(title)
        ax.legend(fontsize=8)
        ax.set_xticks(offsets)

    # Hide unused subplots
    for idx in range(len(metrics), len(axes)):
        axes[idx].set_visible(False)

    fig.suptitle(f"{asset} — Metrics by Offset", fontsize=14, y=1.01)
    fig.tight_layout()
    return fig


def plot_seasonality_heatmap(
    seasonal_stats: pd.DataFrame,
    asset: str,
    metric: str = "breakout_rate",
) -> plt.Figure:
    """Heatmap: rows = months (Jan-Dec), columns = sessions.

    Parameters
    ----------
    seasonal_stats : Output of ``compute_seasonal_stats``, indexed by
        (month, session).
    metric : Column to colour.
    """
    if seasonal_stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    pivot = seasonal_stats[metric].unstack(level="session")
    pivot = pivot.sort_index()

    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels([c.title() for c in pivot.columns])
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels([MONTH_LABELS[m - 1] for m in pivot.index])

    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center",
                    color="white" if val > pivot.values.max() * 0.6 else "black",
                    fontsize=10)

    ax.set_title(f"{asset} — {metric.replace('_', ' ').title()} by Month & Session")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    return fig


def plot_seasonal_line(
    seasonal_stats: pd.DataFrame,
    asset: str,
    metric: str = "breakout_rate",
) -> plt.Figure:
    """Line chart: X = months 1-12, one line per session.

    Parameters
    ----------
    seasonal_stats : Output of ``compute_seasonal_stats``.
    metric : Column to plot.
    """
    if seasonal_stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    sessions = sorted(seasonal_stats.index.get_level_values("session").unique())
    colors = {"sydney": "purple", "asia": "orange", "london": "royalblue", "new_york": "green"}

    fig, ax = plt.subplots(figsize=(10, 6))
    for sess in sessions:
        data = seasonal_stats.xs(sess, level="session")[metric]
        ax.plot(data.index, data.values, "o-", label=sess.title(),
                color=colors.get(sess, "gray"), linewidth=2, markersize=5)

    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_LABELS)
    ax.set_xlabel("Month")
    ax.set_ylabel(metric.replace("_", " ").title())
    ax.set_title(f"{asset} — {metric.replace('_', ' ').title()} by Month")
    ax.legend()
    fig.tight_layout()
    return fig


# ------------------------------------------------------------------ #
#  Day-of-week plots
# ------------------------------------------------------------------ #

def plot_dow_heatmap(
    dow_stats: pd.DataFrame,
    asset: str,
    metric: str = "breakout_rate",
) -> plt.Figure:
    """Heatmap: rows = days of week (Mon-Sun), columns = sessions.

    Parameters
    ----------
    dow_stats : Output of ``compute_dow_stats``, indexed by (dow, session).
    metric : Column to colour.
    """
    if dow_stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    pivot = dow_stats[metric].unstack(level="session")
    pivot = pivot.sort_index()

    fig, ax = plt.subplots(figsize=(8, 5))
    im = ax.imshow(pivot.values, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(np.arange(len(pivot.columns)))
    ax.set_xticklabels([c.title() for c in pivot.columns])
    ax.set_yticks(np.arange(len(pivot.index)))
    ax.set_yticklabels([DOW_LABELS[d] for d in pivot.index])

    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center",
                    color="white" if val > pivot.values.max() * 0.6 else "black",
                    fontsize=10)

    ax.set_title(f"{asset} — {metric.replace('_', ' ').title()} by Day of Week & Session")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    return fig


def plot_dow_line(
    dow_stats: pd.DataFrame,
    asset: str,
    metric: str = "breakout_rate",
) -> plt.Figure:
    """Line chart: X = day of week (0-6), one line per session.

    Parameters
    ----------
    dow_stats : Output of ``compute_dow_stats``.
    metric : Column to plot.
    """
    if dow_stats.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No data", transform=ax.transAxes, ha="center")
        return fig

    sessions = sorted(dow_stats.index.get_level_values("session").unique())
    colors = {"sydney": "purple", "asia": "orange", "london": "royalblue", "new_york": "green"}

    fig, ax = plt.subplots(figsize=(10, 6))
    for sess in sessions:
        data = dow_stats.xs(sess, level="session")[metric]
        ax.plot(data.index, data.values, "o-", label=sess.title(),
                color=colors.get(sess, "gray"), linewidth=2, markersize=6)

    ax.set_xticks(range(7))
    ax.set_xticklabels(DOW_LABELS)
    ax.set_xlabel("Day of Week")
    ax.set_ylabel(metric.replace("_", " ").title())
    ax.set_title(f"{asset} — {metric.replace('_', ' ').title()} by Day of Week")
    ax.legend()
    fig.tight_layout()
    return fig


def plot_drawdown_distribution(
    results: list[BreakoutResult],
    asset: str,
) -> plt.Figure:
    """Grid of histograms showing drawdown-to-MFE distribution per session.

    Each subplot shows the histogram with vertical lines for mean, median,
    and mean + 1 std.  The CV (coefficient of variation) is annotated.

    Parameters
    ----------
    results : List of BreakoutResult (typically for a single offset).
    asset : Asset label for the title.
    """
    # Group drawdown values by session (only breakouts)
    session_data: dict[str, list[float]] = {}
    for r in results:
        if r.breakout_direction is not None:
            sess = r.session_range.session
            session_data.setdefault(sess, []).append(r.drawdown_to_mfe)

    sessions = sorted(session_data.keys())
    n = len(sessions)
    if n == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No breakout data", transform=ax.transAxes, ha="center")
        return fig

    cols = 2
    rows = (n + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=(13, 5 * rows))
    axes = np.array(axes).flatten()

    for i, sess in enumerate(sessions):
        ax = axes[i]
        vals = np.array(session_data[sess])
        mean_v = vals.mean()
        median_v = np.median(vals)
        std_v = vals.std()
        cv = std_v / mean_v if mean_v > 0 else 0

        p25_v = np.percentile(vals, 25)
        p75_v = np.percentile(vals, 75)

        ax.hist(vals, bins=40, color="steelblue", alpha=0.7, edgecolor="black", linewidth=0.5)
        ax.axvline(mean_v, color="red", linestyle="--", linewidth=2, label=f"Mean: {mean_v:.1f}")
        ax.axvline(median_v, color="orange", linestyle="-.", linewidth=2, label=f"Median: {median_v:.1f}")
        ax.axvline(p25_v, color="green", linestyle="--", linewidth=1.5, label=f"P25: {p25_v:.1f}")
        ax.axvline(p75_v, color="red", linestyle="--", linewidth=1.5, label=f"P75: {p75_v:.1f}")
        ax.axvline(mean_v + std_v, color="magenta", linestyle=":", linewidth=2,
                   label=f"Mean+1σ: {mean_v + std_v:.1f}")

        ax.set_title(f"{sess.title()}  (n={len(vals)}, CV={cv:.2f})")
        ax.set_xlabel("Drawdown to MFE (pips)")
        ax.set_ylabel("Frequency")
        ax.legend(fontsize=7)

    for idx in range(len(sessions), len(axes)):
        axes[idx].set_visible(False)

    fig.suptitle(f"{asset} — Drawdown-to-MFE Distribution by Session", fontsize=14, y=1.01)
    fig.tight_layout()
    return fig


def plot_mfe_distribution(
    results: list[BreakoutResult],
    asset: str,
) -> plt.Figure:
    """Grid of histograms showing MFE distribution per session.

    Each subplot shows the histogram with vertical lines for mean, median,
    P25, P75, and mean + 1 std.  The CV (coefficient of variation) is annotated.

    Parameters
    ----------
    results : List of BreakoutResult (typically for a single offset).
    asset : Asset label for the title.
    """
    # Group MFE values by session (only breakouts)
    session_data: dict[str, list[float]] = {}
    for r in results:
        if r.breakout_direction is not None:
            sess = r.session_range.session
            session_data.setdefault(sess, []).append(r.max_favorable_excursion)

    sessions = sorted(session_data.keys())
    n = len(sessions)
    if n == 0:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "No breakout data", transform=ax.transAxes, ha="center")
        return fig

    cols = 2
    rows = (n + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=(13, 5 * rows))
    axes = np.array(axes).flatten()

    for i, sess in enumerate(sessions):
        ax = axes[i]
        vals = np.array(session_data[sess])
        mean_v = vals.mean()
        median_v = np.median(vals)
        std_v = vals.std()
        cv = std_v / mean_v if mean_v > 0 else 0
        p25_v = np.percentile(vals, 25)
        p75_v = np.percentile(vals, 75)

        ax.hist(vals, bins=40, color="goldenrod", alpha=0.7, edgecolor="black", linewidth=0.5)
        ax.axvline(mean_v, color="red", linestyle="--", linewidth=2, label=f"Mean: {mean_v:.1f}")
        ax.axvline(median_v, color="orange", linestyle="-.", linewidth=2, label=f"Median: {median_v:.1f}")
        ax.axvline(p25_v, color="green", linestyle="--", linewidth=1.5, label=f"P25: {p25_v:.1f}")
        ax.axvline(p75_v, color="red", linestyle="--", linewidth=1.5, label=f"P75: {p75_v:.1f}")
        ax.axvline(mean_v + std_v, color="magenta", linestyle=":", linewidth=2,
                   label=f"Mean+1σ: {mean_v + std_v:.1f}")

        ax.set_title(f"{sess.title()}  (n={len(vals)}, CV={cv:.2f})")
        ax.set_xlabel("Max Favorable Excursion (pips)")
        ax.set_ylabel("Frequency")
        ax.legend(fontsize=7)

    for idx in range(len(sessions), len(axes)):
        axes[idx].set_visible(False)

    fig.suptitle(f"{asset} — MFE Distribution by Session", fontsize=14, y=1.01)
    fig.tight_layout()
    return fig
