"""
risk_calculator.py — deterministic risk validation node for the trading agent.
No LLM, no LangChain, no external calls. Pure logic.
"""

from __future__ import annotations

import logging
import math
import os
from datetime import date, datetime, timezone
from typing import Any

try:
    import yaml
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default risk rules — used when risk_rules.yaml is absent
# ---------------------------------------------------------------------------
_DEFAULT_RULES: dict[str, Any] = {
    "max_risk_per_trade_pct": 1.0,       # % of equity at risk per trade
    "max_total_open_risk_pct": 5.0,      # % of equity across all open positions
    "max_correlation_with_open": 0.70,   # reject if directional corr > threshold
    "require_margin_buffer_pct": 20.0,   # free margin must be >= N% of required margin
    "daily_loss_limit_pct": 3.0,         # max % of day-start equity lost per session
    "min_rr_ratio": 1.5,                 # minimum R:R (warning only, never blocks)
    "leverage": 100,
}

_RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "risk_rules.yaml")

# ---------------------------------------------------------------------------
# Pair correlation table
# Source: ~90-day rolling daily correlations — industry standard approximations.
#
# EURUSD-GBPUSD  0.78   both heavily EUR-influenced
# EURUSD-USDCHF -0.92   near-perfect inverse (both EUR/CHF sensitive)
# EURUSD-USDJPY -0.65   risk-off flows drive USD and JPY vs EUR similarly
# AUDUSD-NZDUSD  0.88   Oceanic commodity currencies
# USDJPY-USDCHF  0.75   both USD-base safe-haven pairs
# ---------------------------------------------------------------------------
_CORRELATIONS: dict[frozenset, float] = {
    frozenset({"EURUSD", "GBPUSD"}):  0.78,
    frozenset({"EURUSD", "AUDUSD"}):  0.65,
    frozenset({"EURUSD", "NZDUSD"}):  0.60,
    frozenset({"EURUSD", "USDCHF"}): -0.92,
    frozenset({"EURUSD", "USDJPY"}): -0.65,
    frozenset({"EURUSD", "USDCAD"}): -0.55,
    frozenset({"EURUSD", "EURJPY"}):  0.72,
    frozenset({"GBPUSD", "AUDUSD"}):  0.62,
    frozenset({"GBPUSD", "NZDUSD"}):  0.58,
    frozenset({"GBPUSD", "USDCHF"}): -0.85,
    frozenset({"GBPUSD", "USDJPY"}): -0.60,
    frozenset({"GBPUSD", "USDCAD"}): -0.52,
    frozenset({"GBPUSD", "GBPJPY"}):  0.70,
    frozenset({"AUDUSD", "NZDUSD"}):  0.88,
    frozenset({"AUDUSD", "USDCHF"}): -0.60,
    frozenset({"AUDUSD", "USDJPY"}): -0.45,
    frozenset({"AUDUSD", "USDCAD"}): -0.40,
    frozenset({"NZDUSD", "USDCHF"}): -0.55,
    frozenset({"NZDUSD", "USDJPY"}): -0.42,
    frozenset({"USDJPY", "USDCHF"}):  0.75,
    frozenset({"USDJPY", "USDCAD"}):  0.65,
    frozenset({"USDJPY", "EURJPY"}):  0.85,
    frozenset({"USDJPY", "GBPJPY"}):  0.82,
    frozenset({"USDCHF", "USDCAD"}):  0.70,
    frozenset({"XAUUSD", "EURUSD"}):  0.45,
    frozenset({"XAUUSD", "GBPUSD"}):  0.40,
    frozenset({"XAUUSD", "USDCHF"}): -0.40,
    frozenset({"XAUUSD", "USDJPY"}): -0.35,
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_rules(path: str | None = None) -> dict[str, Any]:
    p = path or _RULES_PATH
    if _HAS_YAML and os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            loaded = yaml.safe_load(f) or {}
        return {**_DEFAULT_RULES, **loaded}
    return dict(_DEFAULT_RULES)


def _pip_size(symbol: str) -> float:
    """One pip expressed in price units."""
    return 0.01 if "JPY" in symbol.upper() else 0.0001


def _pip_value_per_lot(symbol: str, price: float) -> float:
    """USD value of 1 pip for 1 standard lot (100,000 units)."""
    sym = symbol.upper()
    lot = 100_000
    ps = _pip_size(sym)

    if sym.endswith("USD"):
        # EUR/USD, GBP/USD, AUD/USD, NZD/USD — quote currency is USD
        return ps * lot                          # 10.0 for 4-decimal pairs

    if sym.startswith("USD"):
        # USD/JPY, USD/CHF, USD/CAD — quote currency is not USD
        return (ps * lot) / price if price else 10.0

    if sym in ("XAUUSD", "XAGUSD"):
        # Gold/Silver: ~100 oz per lot
        return ps * 100

    # Cross pairs without a direct USD quote — use $10 approximation
    return 10.0


def _trade_risk_usd(entry: float, sl: float, volume: float, symbol: str) -> float:
    """Absolute dollar risk for one proposed trade."""
    ps = _pip_size(symbol)
    pips = abs(entry - sl) / ps
    return pips * _pip_value_per_lot(symbol, entry) * volume


def _position_risk_usd(pos: dict) -> float:
    """Dollar risk of an existing open position using its SL."""
    entry = float(pos.get("price_open") or pos.get("entry_price") or 0.0)
    sl = float(pos.get("sl") or 0.0)
    vol = float(pos.get("volume") or 0.0)
    sym = str(pos.get("symbol") or "")
    if not (entry and sl and vol and sym):
        return 0.0
    return _trade_risk_usd(entry, sl, vol, sym)


def _correlation(sym_a: str, sym_b: str) -> float:
    return _CORRELATIONS.get(frozenset({sym_a.upper(), sym_b.upper()}), 0.0)


def _required_margin(volume: float, price: float, leverage: int) -> float:
    return (volume * 100_000 * price) / leverage


def _resolve_side(pos: dict) -> str:
    """Return 'BUY' or 'SELL' from an MT5 position dict."""
    raw = pos.get("type")
    if isinstance(raw, int):
        return "BUY" if raw == 0 else "SELL"
    return str(raw or pos.get("side") or "").upper()


def _daily_pnl_info(state: dict | None) -> tuple[float, float | None]:
    """
    Return (today_realised_pnl, equity_start_of_day).
    equity_start_of_day is None when unknown (caller uses account balance).
    """
    if state:
        pnl = float(state.get("daily_pnl", 0.0))
        eq0 = state.get("equity_start_of_day")
        return pnl, (float(eq0) if eq0 is not None else None)

    if _HAS_YAML:
        journal = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daily_journal.yaml")
        if os.path.exists(journal):
            with open(journal, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            entry = data.get(date.today().isoformat(), {})
            return float(entry.get("pnl", 0.0)), entry.get("equity_start")

    return 0.0, None


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def evaluate_risk(
    trade_proposal: dict,
    account_info: dict,
    open_positions: list[dict],
    rules: dict | None = None,
    state: dict | None = None,
) -> dict:
    """
    Evaluate the risk of a proposed trade deterministically.

    Parameters
    ----------
    trade_proposal:
        {"symbol", "side", "volume", "entry_price", "sl", "tp", "rr", "rationale"}
    account_info:
        From mt5cli — expects keys: equity, balance, margin_free (or free_margin),
        leverage (optional, falls back to rules["leverage"]).
    open_positions:
        List of open position dicts from mt5cli.positions.get_positions().
    rules:
        Override risk rules dict. If None, loaded from risk_rules.yaml (or defaults).
    state:
        LangGraph state slice. Optional keys: daily_pnl, equity_start_of_day.

    Returns
    -------
    dict matching the schema:
        checks_run, verdict, reasons_blocking, reasons_warning,
        max_loss_usd_if_filled, pct_of_equity_at_risk,
        computed_position_size_lots, evaluated_at.
    """
    if rules is None:
        rules = _load_rules()

    # --- Proposal fields ---
    symbol: str = str(trade_proposal["symbol"])
    side: str = str(trade_proposal["side"]).upper()
    proposed_volume: float = float(trade_proposal["volume"])
    sl: float = float(trade_proposal["sl"])
    tp: float = float(trade_proposal.get("tp") or 0.0)
    rr: float = float(trade_proposal.get("rr") or 0.0)
    entry_price: float = float(trade_proposal.get("entry_price") or 0.0)

    # --- Account fields ---
    equity: float = float(account_info.get("equity") or account_info.get("balance") or 1.0)
    balance: float = float(account_info.get("balance") or equity)
    free_margin: float = float(
        account_info.get("margin_free")
        or account_info.get("free_margin")
        or equity
    )
    leverage: int = int(
        rules.get("leverage")
        or account_info.get("leverage")
        or 100
    )

    # Estimate entry from SL/TP/RR when not provided
    if not entry_price:
        if rr and sl and tp:
            entry_price = sl + abs(tp - sl) / (1.0 + rr)
        elif sl:
            entry_price = sl * 1.01 if side == "BUY" else sl * 0.99

    checks: list[dict] = []
    reasons_blocking: list[str] = []
    reasons_warning: list[str] = []
    auto_resized = False
    computed_volume = proposed_volume

    # --- Precompute original risk (may be updated by auto-resize) ---
    original_max_loss = _trade_risk_usd(entry_price, sl, proposed_volume, symbol)
    max_loss_usd = original_max_loss
    pct_equity = (max_loss_usd / equity * 100.0) if equity else 0.0

    # =======================================================================
    # (a) max_risk_per_trade_pct
    # =======================================================================
    limit_pct: float = float(rules["max_risk_per_trade_pct"])
    limit_usd: float = equity * limit_pct / 100.0
    warn_usd: float = limit_usd * 0.70

    passed_a = original_max_loss <= limit_usd
    auto_resize_check: dict | None = None

    if passed_a:
        detail_a = (
            f"{original_max_loss:.2f} USD <= limit {limit_usd:.2f} USD ({limit_pct}% equity)"
        )
        if original_max_loss > warn_usd:
            reasons_warning.append(
                f"Risk {original_max_loss:.2f} USD is >70% of the {limit_pct}% per-trade limit"
            )
    else:
        detail_a = (
            f"{original_max_loss:.2f} USD exceeds limit {limit_usd:.2f} USD ({limit_pct}% equity)"
        )
        # Attempt auto-resize to the maximum compliant volume
        ps = _pip_size(symbol)
        pips = round(abs(entry_price - sl) / ps, 1)   # round to 0.1 pip to avoid FP noise
        pvl = _pip_value_per_lot(symbol, entry_price)
        if pips > 0 and pvl > 0:
            raw_max = limit_usd / (pips * pvl)
            computed_volume = max(math.floor(raw_max * 100) / 100, 0.01)
            auto_resized = True
            max_loss_usd = _trade_risk_usd(entry_price, sl, computed_volume, symbol)
            pct_equity = (max_loss_usd / equity * 100.0) if equity else 0.0
            auto_resize_check = {
                "name": "auto_resized",
                "passed": True,
                "detail": (
                    f"Volume reduced {proposed_volume} -> {computed_volume} lots "
                    f"to respect {limit_pct}% risk limit ({limit_usd:.2f} USD)"
                ),
                "value": computed_volume,
            }
            reasons_warning.append(
                f"Volume auto-adjusted {proposed_volume} -> {computed_volume} lots "
                f"(max risk {limit_pct}% = {limit_usd:.2f} USD)"
            )
        else:
            reasons_blocking.append(
                f"Risk {original_max_loss:.2f} USD exceeds {limit_pct}% limit "
                f"({limit_usd:.2f} USD) and cannot be auto-sized (zero pip distance)"
            )

    checks.append({
        "name": "max_risk_per_trade_pct",
        "passed": passed_a,
        "detail": detail_a,
        "value": round(original_max_loss, 4),
    })
    if auto_resize_check:
        checks.append(auto_resize_check)

    # =======================================================================
    # (b) max_total_open_risk_pct
    # =======================================================================
    open_risk_usd = sum(_position_risk_usd(p) for p in open_positions)
    total_risk_usd = open_risk_usd + max_loss_usd
    total_limit_pct: float = float(rules["max_total_open_risk_pct"])
    total_limit_usd: float = equity * total_limit_pct / 100.0
    passed_b = total_risk_usd <= total_limit_usd

    checks.append({
        "name": "max_total_open_risk_pct",
        "passed": passed_b,
        "detail": (
            f"Open risk {open_risk_usd:.2f} + proposed {max_loss_usd:.2f} = "
            f"{total_risk_usd:.2f} USD vs limit {total_limit_usd:.2f} USD ({total_limit_pct}%)"
        ),
        "value": round(total_risk_usd, 4),
    })
    if not passed_b:
        reasons_blocking.append(
            f"Total open risk {total_risk_usd:.2f} USD exceeds "
            f"{total_limit_pct}% equity limit ({total_limit_usd:.2f} USD)"
        )

    # =======================================================================
    # (c) correlation_with_open_positions
    # =======================================================================
    max_corr: float = float(rules["max_correlation_with_open"])
    moderate_low = 0.5
    passed_c = True
    corr_details: list[str] = []

    for pos in open_positions:
        pos_sym = str(pos.get("symbol") or "")
        if not pos_sym or pos_sym.upper() == symbol.upper():
            continue  # same symbol — sizing check applies, not correlation

        pos_side = _resolve_side(pos)
        corr = _correlation(symbol, pos_sym)
        if corr == 0.0:
            continue  # unknown pair, skip

        abs_corr = abs(corr)
        # Directional exposure increases when:
        #   same side + positive corr  (BUY EUR / BUY GBP — both rally together)
        #   opposite side + negative corr (SELL EUR / BUY USD pairs — move against account)
        increases_exposure = (side == pos_side and corr > 0) or (
            side != pos_side and corr < 0
        )

        if increases_exposure and abs_corr > max_corr:
            passed_c = False
            msg = (
                f"High correlation ({corr:.2f}) with existing {pos_sym} {pos_side} "
                f"— increases directional exposure"
            )
            corr_details.append(msg)
            reasons_blocking.append(msg)
        elif increases_exposure and moderate_low <= abs_corr <= max_corr:
            msg = f"Moderate correlation ({corr:.2f}) with existing {pos_sym} {pos_side}"
            corr_details.append(msg)
            reasons_warning.append(msg)

    checks.append({
        "name": "correlation_with_open_positions",
        "passed": passed_c,
        "detail": "; ".join(corr_details) if corr_details else "No significant correlations",
        "value": sum(1 for d in corr_details if "High" in d),
    })

    # =======================================================================
    # (d) margin_availability
    # =======================================================================
    req_margin = _required_margin(computed_volume, entry_price, leverage)
    buffer_pct: float = float(rules["require_margin_buffer_pct"])
    min_free_after = req_margin * (buffer_pct / 100.0)
    free_after = free_margin - req_margin
    passed_d = free_after >= min_free_after

    checks.append({
        "name": "margin_availability",
        "passed": passed_d,
        "detail": (
            f"Required {req_margin:.2f} USD, free after {free_after:.2f} USD, "
            f"buffer needed {min_free_after:.2f} USD ({buffer_pct}% of required)"
        ),
        "value": round(free_after, 4),
    })
    if not passed_d:
        reasons_blocking.append(
            f"Insufficient margin: free after trade {free_after:.2f} USD "
            f"< required buffer {min_free_after:.2f} USD"
        )

    # =======================================================================
    # (e) daily_loss_limit
    # =======================================================================
    today_pnl, eq_start = _daily_pnl_info(state)
    eq_start = eq_start if eq_start is not None else balance
    daily_limit_pct: float = float(rules["daily_loss_limit_pct"])
    daily_limit_usd: float = eq_start * daily_limit_pct / 100.0
    current_loss_usd = abs(min(today_pnl, 0.0))     # already realised today
    projected_loss = current_loss_usd + max_loss_usd  # worst case if trade hits SL
    passed_e = projected_loss <= daily_limit_usd

    checks.append({
        "name": "daily_loss_limit",
        "passed": passed_e,
        "detail": (
            f"Realised today {today_pnl:.2f} USD + max new loss {max_loss_usd:.2f} USD = "
            f"{projected_loss:.2f} USD vs limit {daily_limit_usd:.2f} USD ({daily_limit_pct}%)"
        ),
        "value": round(projected_loss, 4),
    })
    if not passed_e:
        reasons_blocking.append(
            f"Daily loss limit: projected {projected_loss:.2f} USD "
            f"exceeds {daily_limit_pct}% limit ({daily_limit_usd:.2f} USD)"
        )

    # =======================================================================
    # (f) min_rr_ratio  — warning only, never blocks
    # =======================================================================
    min_rr: float = float(rules["min_rr_ratio"])
    passed_f = rr >= min_rr

    checks.append({
        "name": "min_rr_ratio",
        "passed": passed_f,
        "detail": f"R:R {rr:.2f} vs minimum {min_rr:.2f}",
        "value": rr,
    })
    if not passed_f:
        reasons_warning.append(
            f"R:R {rr:.2f} below minimum {min_rr:.2f} (human override allowed)"
        )

    # =======================================================================
    # Verdict
    # =======================================================================
    if reasons_blocking:
        verdict = "rejected"
    elif reasons_warning or auto_resized:
        verdict = "warning"
    else:
        verdict = "approved"

    result: dict = {
        "checks_run": checks,
        "verdict": verdict,
        "reasons_blocking": reasons_blocking,
        "reasons_warning": reasons_warning,
        "max_loss_usd_if_filled": round(max_loss_usd, 4),
        "pct_of_equity_at_risk": round(pct_equity, 4),
        "computed_position_size_lots": round(computed_volume, 4),
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }

    logger.info(
        "risk_eval | %s %s proposed=%.2f computed=%.2f | verdict=%s | "
        "blocking=%d warning=%d",
        side,
        symbol,
        proposed_volume,
        computed_volume,
        verdict,
        len(reasons_blocking),
        len(reasons_warning),
    )

    return result
