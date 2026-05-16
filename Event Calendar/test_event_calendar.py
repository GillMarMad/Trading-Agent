"""
test_event_calendar.py — pytest suite for event_calendar.

All Selenium / network calls are mocked — no real browser is launched.

Coverage:
  1. Happy path   — scraping returns events; schema is correct; cache is written.
  2. Cache fallback — scraping fails; stale cache is returned (no error key).
  3. Block trigger — high-impact event < 4 h → should_block_trade=True.
  4. No-data safe  — no cache + scraping fails → empty result, no exception.
  5. Currency filter — events for unlisted currencies are excluded.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

import event_calendar as ec


# ── Helpers ────────────────────────────────────────────────────────────────────

def _raw_event(
    hours_from_now: float,
    currency: str = "USD",
    impact: str = "high",
    event_name: str = "CPI YoY",
) -> dict:
    dt = datetime.now(timezone.utc) + timedelta(hours=hours_from_now)
    return {
        "datetime_utc": dt.isoformat(),
        "currency":     currency,
        "event_name":   event_name,
        "impact":       impact,
        "actual":       None,
        "forecast":     0.2,
        "previous":     0.1,
    }


# ── Test 1: Happy path — scraping returns events ────────────────────────────────

def test_happy_path_scraping(tmp_path, monkeypatch):
    """Successful scrape: schema is correct, high-impact event < 4 h blocks trade."""
    raw = [
        _raw_event(2.0,  "USD", "high",   "CPI MoM"),
        _raw_event(12.0, "EUR", "medium", "GDP QoQ"),
        _raw_event(48.0, "GBP", "high",   "BoE Rate"),
    ]

    monkeypatch.setattr(ec, "CACHE_PATH",       str(tmp_path / "cache.json"))
    monkeypatch.setattr(ec, "_scrape_calendar", lambda: raw)

    result = ec.fetch_economic_events(lookahead_hours=72, currencies=None, min_impact="high")

    # Top-level schema
    assert "fetched_at" in result
    assert result["lookahead_hours"] == 72
    assert isinstance(result["events"], list)
    assert isinstance(result["should_block_trade"], bool)
    assert isinstance(result["blocking_event_within_hours"], float)

    # min_impact="high" keeps only high events
    for ev in result["events"]:
        assert ev["impact"] == "high"

    # Required fields on every event
    required_event_keys = {
        "datetime_utc", "currency", "event_name", "impact",
        "previous", "forecast", "actual", "hours_until",
    }
    for ev in result["events"]:
        assert required_event_keys <= ev.keys()

    # USD CPI in 2 h → block
    assert result["should_block_trade"] is True
    assert result["blocking_event_within_hours"] <= ec.BLOCK_HORIZON_HOURS

    # Cache was persisted
    import os
    assert os.path.exists(ec.CACHE_PATH)


# ── Test 2: Scraping failure falls back to stale cache ─────────────────────────

def test_fallback_to_stale_cache(tmp_path, monkeypatch):
    """When scraping returns None, the module must serve data from the stale cache."""
    raw = [_raw_event(10.0, "USD", "high", "NFP")]
    stale_ts   = (datetime.now(timezone.utc) - timedelta(hours=3)).isoformat()
    cache_file = tmp_path / "cache.json"
    cache_file.write_text(
        json.dumps({"fetched_at": stale_ts, "_raw_events": raw}),
        encoding="utf-8",
    )

    monkeypatch.setattr(ec, "CACHE_PATH",       str(cache_file))
    monkeypatch.setattr(ec, "_scrape_calendar", lambda: None)  # scraping fails

    result = ec.fetch_economic_events(lookahead_hours=24, min_impact="low")

    # Must return data from stale cache, not an error dict
    assert len(result["events"]) >= 1
    assert "error" not in result


# ── Test 3: High-impact event inside 4 h sets should_block_trade ───────────────

def test_high_impact_within_4h_blocks_trade(tmp_path, monkeypatch):
    """should_block_trade must be True when a high-impact event is < 4 h away."""
    raw = [
        _raw_event(3.5, "USD", "high",   "FOMC Decision"),
        _raw_event(6.0, "EUR", "medium", "PMI Flash"),
    ]

    monkeypatch.setattr(ec, "CACHE_PATH",       str(tmp_path / "cache.json"))
    monkeypatch.setattr(ec, "_scrape_calendar", lambda: raw)

    result = ec.fetch_economic_events(lookahead_hours=72, min_impact="low")

    assert result["should_block_trade"] is True
    assert result["blocking_event_within_hours"] <= ec.BLOCK_HORIZON_HOURS


# ── Test 4: No cache + scraping fails → safe empty fallback ────────────────────

def test_no_data_returns_safe_fallback(tmp_path, monkeypatch):
    """Neither cache nor scraping available — must return empty result, not raise."""
    monkeypatch.setattr(ec, "CACHE_PATH",       str(tmp_path / "nonexistent_cache.json"))
    monkeypatch.setattr(ec, "_scrape_calendar", lambda: None)

    result = ec.fetch_economic_events()

    assert result["events"] == []
    assert result["should_block_trade"] is False
    assert "error" in result


# ── Test 5: Currency filter excludes other currencies ─────────────────────────

def test_currency_filter_excludes_others(tmp_path, monkeypatch):
    """Events for currencies not in the requested list must be absent from output."""
    raw = [
        _raw_event(1.0, "USD", "high", "CPI"),
        _raw_event(2.0, "EUR", "high", "HICP"),
        _raw_event(3.0, "GBP", "high", "CPI"),
    ]

    monkeypatch.setattr(ec, "CACHE_PATH",       str(tmp_path / "cache.json"))
    monkeypatch.setattr(ec, "_scrape_calendar", lambda: raw)

    result = ec.fetch_economic_events(currencies=["USD"], min_impact="low")

    returned_currencies = {ev["currency"] for ev in result["events"]}
    assert returned_currencies == {"USD"}
    assert "EUR" not in returned_currencies
    assert "GBP" not in returned_currencies
