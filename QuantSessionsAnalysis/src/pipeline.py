"""Parallel pipeline runner for multi-asset / multi-offset analysis."""

import copy

from .data_loader import load_csv, load_config
from .range_builder import build_ranges
from .breakout_analyzer import analyze_breakouts


def run_asset_offsets(args):
    """Process all offsets for a single asset.

    Designed to run in a subprocess — loads its own copy of the data
    to avoid pickling large DataFrames across process boundaries.

    Parameters
    ----------
    args : tuple of (asset, csv_path, config, offsets)

    Returns
    -------
    (asset, {offset: [BreakoutResult, ...]})
    """
    asset, csv_path, config, offsets = args
    df = load_csv(csv_path)
    results = {}
    for offset in offsets:
        cfg = copy.deepcopy(config)
        cfg["range"]["offset_minutes"] = offset
        ranges = build_ranges(df, cfg, asset=asset)
        res = analyze_breakouts(df, ranges, cfg, asset=asset)
        results[offset] = res
    return asset, results
