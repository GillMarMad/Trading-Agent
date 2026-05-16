"""
test_risk_calculator.py — pytest suite for risk_calculator.evaluate_risk.

Accounts use equity=10 000 USD, leverage=100, free_margin=5 000 USD unless
a test explicitly overrides those values.

Pip maths for EURUSD sanity check:
  pip_size = 0.0001, pip_value_per_lot = $10
  50-pip SL on 0.05 lots -> risk = 50 * 10 * 0.05 = $25
"""

import pytest
from risk_calculator import evaluate_risk

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

RULES = {
    "max_risk_per_trade_pct": 1.0,      # $100 on $10k equity
    "max_total_open_risk_pct": 5.0,     # $500
    "max_correlation_with_open": 0.70,
    "require_margin_buffer_pct": 20.0,
    "daily_loss_limit_pct": 3.0,        # $300 on $10k equity
    "min_rr_ratio": 1.5,
    "leverage": 100,
}

ACCOUNT = {
    "equity": 10_000.0,
    "balance": 10_000.0,
    "margin_free": 5_000.0,
    "leverage": 100,
}

def _proposal(**overrides) -> dict:
    base = {
        "symbol": "EURUSD",
        "side": "BUY",
        "volume": 0.05,
        "entry_price": 1.1000,
        "sl": 1.0950,   # 50 pips -> $25 risk on 0.05 lots
        "tp": 1.1100,
        "rr": 2.0,
        "rationale": "test",
    }
    base.update(overrides)
    return base

def _check(result: dict, name: str) -> dict:
    """Return the check dict with the given name from checks_run."""
    for c in result["checks_run"]:
        if c["name"] == name:
            return c
    raise KeyError(f"check '{name}' not found in checks_run")


# ---------------------------------------------------------------------------
# 1. Trade that passes every check → approved
# ---------------------------------------------------------------------------

def test_approved_clean_trade():
    result = evaluate_risk(
        trade_proposal=_proposal(),
        account_info=ACCOUNT,
        open_positions=[],
        rules=RULES,
    )
    assert result["verdict"] == "approved"
    assert result["reasons_blocking"] == []
    assert result["max_loss_usd_if_filled"] == pytest.approx(25.0, abs=0.01)
    assert result["pct_of_equity_at_risk"] == pytest.approx(0.25, abs=0.01)
    assert result["computed_position_size_lots"] == pytest.approx(0.05, abs=0.001)
    # All named checks must be present
    names = {c["name"] for c in result["checks_run"]}
    for expected in [
        "max_risk_per_trade_pct",
        "max_total_open_risk_pct",
        "correlation_with_open_positions",
        "margin_availability",
        "daily_loss_limit",
        "min_rr_ratio",
    ]:
        assert expected in names
    assert "evaluated_at" in result


# ---------------------------------------------------------------------------
# 2. Volume far too large → auto-resize → warning (not rejected)
# ---------------------------------------------------------------------------

def test_auto_resize_excessive_risk():
    # 2 lots on a 100-pip SL -> risk = 100 * $10 * 2 = $2 000 >> $100 limit
    proposal = _proposal(volume=2.0, sl=1.0900, tp=1.1200, rr=2.0)
    result = evaluate_risk(
        trade_proposal=proposal,
        account_info=ACCOUNT,
        open_positions=[],
        rules=RULES,
    )
    assert result["verdict"] == "warning"
    assert result["reasons_blocking"] == []
    assert any("auto" in w.lower() for w in result["reasons_warning"])

    # auto_resized check must be present and passed
    auto_check = _check(result, "auto_resized")
    assert auto_check["passed"] is True

    # Original check must show failed (proposed volume exceeded)
    orig_check = _check(result, "max_risk_per_trade_pct")
    assert orig_check["passed"] is False

    # Computed volume respects the 1% limit
    # limit = $100, pips = 100, pvl = $10 -> max_vol = 0.10 lots
    assert result["computed_position_size_lots"] == pytest.approx(0.10, abs=0.001)
    # Resized loss must be at or below $100
    assert result["max_loss_usd_if_filled"] <= 100.0 + 0.01


# ---------------------------------------------------------------------------
# 3. Existing positions push total open risk over the limit → rejected
# ---------------------------------------------------------------------------

def test_reject_total_open_risk():
    # Existing EURUSD position with high SL distance -> $480 of open risk
    # (same symbol skips correlation check)
    # 0.05-lot proposed trade -> +$25 -> total $505 > $500 limit
    existing = [
        {
            "symbol": "EURUSD",
            "type": 0,          # BUY
            "price_open": 1.1000,
            "sl": 1.0040,       # 960 pips
            "volume": 0.05,     # 960 * $10 * 0.05 = $480
        }
    ]
    result = evaluate_risk(
        trade_proposal=_proposal(),
        account_info=ACCOUNT,
        open_positions=existing,
        rules=RULES,
    )
    assert result["verdict"] == "rejected"
    assert any("total" in r.lower() or "open risk" in r.lower() for r in result["reasons_blocking"])
    total_check = _check(result, "max_total_open_risk_pct")
    assert total_check["passed"] is False


# ---------------------------------------------------------------------------
# 4. Correlated open position in same direction → rejected
# ---------------------------------------------------------------------------

def test_reject_correlated_position():
    # GBPUSD BUY open + proposing EURUSD BUY
    # corr(EURUSD, GBPUSD) = 0.78 > 0.70 threshold -> rejected
    existing = [
        {
            "symbol": "GBPUSD",
            "type": 0,          # BUY
            "price_open": 1.2500,
            "sl": 1.2450,
            "volume": 0.05,     # 50 pips * $10 * 0.05 = $25 risk
        }
    ]
    result = evaluate_risk(
        trade_proposal=_proposal(),
        account_info=ACCOUNT,
        open_positions=existing,
        rules=RULES,
    )
    assert result["verdict"] == "rejected"
    assert any("correlation" in r.lower() or "High correlation" in r for r in result["reasons_blocking"])
    corr_check = _check(result, "correlation_with_open_positions")
    assert corr_check["passed"] is False
    assert corr_check["value"] >= 1   # at least one high-correlation violation


# ---------------------------------------------------------------------------
# 5. Insufficient free margin → rejected
# ---------------------------------------------------------------------------

def test_reject_insufficient_margin():
    # 1 lot EURUSD @ 1.1000 -> required margin = (1 * 100 000 * 1.1) / 100 = $1 100
    # free margin = $200 -> free after = -$900, buffer needed = $220 -> rejected
    tight_account = {**ACCOUNT, "margin_free": 200.0}
    # Use a very tight SL so check (a) passes ($10 risk < $100 limit)
    proposal = _proposal(volume=1.0, sl=1.0999, tp=1.1001, rr=1.0)
    result = evaluate_risk(
        trade_proposal=proposal,
        account_info=tight_account,
        open_positions=[],
        rules=RULES,
    )
    assert result["verdict"] == "rejected"
    assert any("margin" in r.lower() for r in result["reasons_blocking"])
    margin_check = _check(result, "margin_availability")
    assert margin_check["passed"] is False


# ---------------------------------------------------------------------------
# 6. R:R below minimum → warning only, not rejected
# ---------------------------------------------------------------------------

def test_warning_low_rr():
    # rr=1.2 < min_rr=1.5 -> warning but no block
    proposal = _proposal(rr=1.2, tp=1.1060)
    result = evaluate_risk(
        trade_proposal=proposal,
        account_info=ACCOUNT,
        open_positions=[],
        rules=RULES,
    )
    assert result["verdict"] == "warning"
    assert result["reasons_blocking"] == []
    assert any("r:r" in w.lower() or "rr" in w.lower() for w in result["reasons_warning"])
    rr_check = _check(result, "min_rr_ratio")
    assert rr_check["passed"] is False
    assert rr_check["value"] == pytest.approx(1.2)


# ---------------------------------------------------------------------------
# 7. Daily loss limit already near breach → rejected
# ---------------------------------------------------------------------------

def test_reject_daily_loss_limit():
    # Already down $280 today; limit = 3% of $10k = $300
    # Proposed max loss = $25 -> projected $305 > $300 -> rejected
    state = {
        "daily_pnl": -280.0,
        "equity_start_of_day": 10_000.0,
    }
    result = evaluate_risk(
        trade_proposal=_proposal(),
        account_info=ACCOUNT,
        open_positions=[],
        rules=RULES,
        state=state,
    )
    assert result["verdict"] == "rejected"
    assert any("daily" in r.lower() for r in result["reasons_blocking"])
    daily_check = _check(result, "daily_loss_limit")
    assert daily_check["passed"] is False
    assert daily_check["value"] == pytest.approx(305.0, abs=0.1)


# ---------------------------------------------------------------------------
# 8. Fresh account, no open positions — only individual checks apply
# ---------------------------------------------------------------------------

def test_approved_empty_account():
    # Large fresh account; every limit is well within range
    big_account = {
        "equity": 50_000.0,
        "balance": 50_000.0,
        "margin_free": 50_000.0,
        "leverage": 100,
    }
    # 0.10 lots USDJPY, 50-pip SL
    # pip_value_per_lot = (0.01 * 100 000) / 150 = 6.67 USD
    # risk = 50 * 6.67 * 0.10 = $33.3 vs limit = 1% * $50k = $500
    proposal = {
        "symbol": "USDJPY",
        "side": "BUY",
        "volume": 0.10,
        "entry_price": 150.00,
        "sl": 149.50,
        "tp": 151.00,
        "rr": 2.0,
        "rationale": "test",
    }
    result = evaluate_risk(
        trade_proposal=proposal,
        account_info=big_account,
        open_positions=[],
        rules=RULES,
    )
    assert result["verdict"] == "approved"
    assert result["reasons_blocking"] == []
    assert result["reasons_warning"] == []
    assert result["computed_position_size_lots"] == pytest.approx(0.10, abs=0.001)

    # Verify correlation check passes trivially with no positions
    corr_check = _check(result, "correlation_with_open_positions")
    assert corr_check["passed"] is True
    assert corr_check["value"] == 0


# ---------------------------------------------------------------------------
# Bonus: output schema completeness
# ---------------------------------------------------------------------------

def test_output_schema_complete():
    result = evaluate_risk(
        trade_proposal=_proposal(),
        account_info=ACCOUNT,
        open_positions=[],
        rules=RULES,
    )
    required_keys = {
        "checks_run",
        "verdict",
        "reasons_blocking",
        "reasons_warning",
        "max_loss_usd_if_filled",
        "pct_of_equity_at_risk",
        "computed_position_size_lots",
        "evaluated_at",
    }
    assert required_keys <= result.keys()
    assert result["verdict"] in ("approved", "warning", "rejected")
    assert isinstance(result["checks_run"], list)
    for c in result["checks_run"]:
        assert {"name", "passed", "detail", "value"} <= c.keys()
