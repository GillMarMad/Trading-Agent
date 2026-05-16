"""Export all strategy backtest charts as PNG files."""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.data_loader import load_csv, load_config
from src.range_builder import build_ranges
from src.breakout_analyzer import analyze_breakouts
from src.strategy_simulator import simulate_fixed_tp_sl, trades_to_dataframe
from src.strategy_analysis import (
    compute_overall_stats, compute_range_size_analysis,
    compute_time_to_outcome, compute_dow_seasonality, compute_monthly_seasonality,
    compute_yearly_stats, compute_equity_curve, compute_streaks,
    compute_breakout_timing,
    plot_outcome_pie, plot_equity_curve, plot_range_size_win_rate,
    plot_time_to_outcome, plot_dow_win_rate, plot_monthly_win_rate,
    plot_yearly_consistency, plot_streak_distribution,
    plot_breakout_timing_win_rate, plot_range_size_heatmap,
)

OUT = os.path.join(os.path.dirname(__file__), "charts")

# --- Setup ---
config = load_config(os.path.join(os.path.dirname(__file__), "..", "config", "settings.yaml"))
df = load_csv(os.path.join(os.path.dirname(__file__), "..", "data", "DUKASCOPY_GBPUSD_M5.csv"))
print(f"Loaded {len(df):,} candles")

ranges = build_ranges(df, config, asset="GBPUSD")
results = analyze_breakouts(df, ranges, config, asset="GBPUSD")
trades = simulate_fixed_tp_sl(results, df, tp_pips=10.0, sl_pips=10.0,
                               pip_multiplier=10000.0, session_filter="asia")
trades_df = trades_to_dataframe(trades)
print(f"Simulated {len(trades_df):,} trades")

# --- Charts ---
def save(fig, name):
    path = os.path.join(OUT, f"{name}.png")
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  Saved {name}.png")

# 1. Outcome pie
save(plot_outcome_pie(trades_df), "01_outcome_pie")

# 2. Equity curve
eq_df = compute_equity_curve(trades_df)
save(plot_equity_curve(eq_df), "02_equity_curve")

# 3. Yearly consistency
yearly_df = compute_yearly_stats(trades_df)
save(plot_yearly_consistency(yearly_df), "03_yearly_consistency")

# 4. Range size win rate
range_df = compute_range_size_analysis(trades_df, bin_width=5.0)
save(plot_range_size_win_rate(range_df), "04_range_size_winrate")

# 5. Range size heatmap
save(plot_range_size_heatmap(trades_df, bin_width=5.0), "05_range_size_heatmap")

# 6. Time to outcome
save(plot_time_to_outcome(trades_df), "06_time_to_outcome")

# 7. DOW win rate
dow_df = compute_dow_seasonality(trades_df)
save(plot_dow_win_rate(dow_df), "07_dow_winrate")

# 8. Monthly win rate
monthly_df = compute_monthly_seasonality(trades_df)
save(plot_monthly_win_rate(monthly_df), "08_monthly_winrate")

# 9. Streak distribution
streaks = compute_streaks(trades_df)
save(plot_streak_distribution(streaks), "09_streak_distribution")

# 10. Breakout timing
timing_df = compute_breakout_timing(trades_df)
save(plot_breakout_timing_win_rate(timing_df), "10_breakout_timing")

# 11. Filtered equity overlay
min_range, max_range = 5.0, 30.0
filtered_df = trades_df[
    (trades_df['range_size_pips'] >= min_range) &
    (trades_df['range_size_pips'] <= max_range)
].copy()
eq_orig = compute_equity_curve(trades_df)
eq_filt = compute_equity_curve(filtered_df)

x_orig = np.asarray(eq_orig['trade_number'], dtype=float)
y_orig = np.asarray(eq_orig['cumulative_pnl'], dtype=float)
dd_orig = np.asarray(eq_orig['drawdown'], dtype=float)
x_filt = np.asarray(eq_filt['trade_number'], dtype=float)
y_filt = np.asarray(eq_filt['cumulative_pnl'], dtype=float)
dd_filt = np.asarray(eq_filt['drawdown'], dtype=float)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), gridspec_kw={'height_ratios': [3, 1]})
ax1.plot(x_orig, y_orig, color='royalblue', linewidth=1, alpha=0.7, label='Original')
ax1.plot(x_filt, y_filt, color='green', linewidth=1.5, label=f'Filtered ({min_range}-{max_range} pips)')
ax1.axhline(0, color='gray', linewidth=0.8, linestyle='--')
ax1.set_ylabel('Cumulative P&L (pips)')
ax1.set_title('Equity Curve: Original vs Filtered', fontsize=14)
ax1.legend(fontsize=12)
ax1.grid(True, alpha=0.3)
ax2.fill_between(x_orig, dd_orig, 0, color='blue', alpha=0.2, label='Original DD')
ax2.fill_between(x_filt, dd_filt, 0, color='green', alpha=0.3, label='Filtered DD')
ax2.set_ylabel('Drawdown (pips)')
ax2.set_xlabel('Trade Number')
ax2.legend(fontsize=10)
ax2.grid(True, alpha=0.3)
fig.tight_layout()
save(fig, "11_filtered_equity_overlay")

print("\nAll charts exported!")
