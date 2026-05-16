"""
event_calendar.py
-----------------
Fetches upcoming economic events from investing.com/economic-calendar/
using Selenium + undetected-chromedriver (same driver pattern as extract_indicator.py).

Cache: local JSON, 1-hour TTL — events don't change minute-to-minute.
Never raises exceptions; the LangGraph agent graph must not crash.
"""

from __future__ import annotations

import json
import logging
import os
import random
import time
from datetime import datetime, timedelta, timezone
from typing import TypedDict

import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from langchain_core.tools import tool
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logger = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────────────────────
HEADLESS            = False   # set True once CF bypass is reliable
PAGE_TIMEOUT        = 60      # seconds waiting for event rows
CF_TIMEOUT          = 90      # seconds waiting for CF clearance
DELAY_MIN           = 1.5     # polite delay between driver actions
DELAY_MAX           = 3.0
CACHE_TTL_SECONDS   = 3_600   # 1 hour
BLOCK_HORIZON_HOURS = 4.0     # hours — events closer than this block trading

_DIR       = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(_DIR, "_ec_cache.json")

CALENDAR_URL     = "https://www.investing.com/economic-calendar/"
MAJOR_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "NZD"}

_IMPACT_RANK: dict[str, int] = {"low": 0, "medium": 1, "high": 2}

# Selectors tried in order for the "This Week" tab
_WEEK_SELECTORS = (
    "a#thisWeekBtn",
    "[data-tab='thisWeek']",
    "a[data-id='thisWeek']",
    "li[data-tab='thisWeek'] a",
)


# ── TypedDict schemas ──────────────────────────────────────────────────────────

class EconomicEvent(TypedDict):
    datetime_utc: str
    currency:     str
    event_name:   str
    impact:       str           # "low" | "medium" | "high"
    previous:     float | None
    forecast:     float | None
    actual:       float | None
    hours_until:  float


class CalendarResult(TypedDict):
    fetched_at:                  str
    lookahead_hours:             int
    events:                      list[EconomicEvent]
    blocking_event_within_hours: float
    should_block_trade:          bool


# ── Driver singleton ───────────────────────────────────────────────────────────
_driver: uc.Chrome | None = None


def _start_driver() -> None:
    global _driver
    opts = uc.ChromeOptions()
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-setuid-sandbox")
    opts.add_argument("--window-size=1366,768")
    opts.add_argument("--lang=en-US")
    if HEADLESS:
        opts.add_argument("--headless=new")
    _driver = uc.Chrome(options=opts, use_subprocess=True, version_main=145)
    _driver.implicitly_wait(0)


def close_driver() -> None:
    """Shut down the shared browser. Call after all calendar fetches."""
    global _driver
    if _driver is not None:
        try:
            _driver.quit()
        except Exception:
            pass
        _driver = None


def _ensure_driver() -> None:
    global _driver
    if _driver is None:
        _start_driver()


# ── CF clearance ───────────────────────────────────────────────────────────────

def _wait_cf_clear(timeout: int = CF_TIMEOUT) -> bool:
    """Return True once the Cloudflare interstitial is gone."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            title = _driver.title.lower()
        except WebDriverException:
            return False
        if "just a moment" in title or "please wait" in title:
            time.sleep(1.5)
            continue
        return True
    return False


# ── Value / impact parsing ─────────────────────────────────────────────────────

def _parse_float(text: str | None) -> float | None:
    """Convert investing.com display strings like '1.2%', '450K', '-' to float | None."""
    if not text:
        return None
    text = text.strip()
    if text in ("", "-", "—", "N/A"):
        return None
    multiplier = 1.0
    clean = text.replace(",", "").replace("%", "")
    upper = clean.upper()
    if upper.endswith("T"):
        multiplier, clean = 1e12, clean[:-1]
    elif upper.endswith("B"):
        multiplier, clean = 1e9,  clean[:-1]
    elif upper.endswith("M"):
        multiplier, clean = 1e6,  clean[:-1]
    elif upper.endswith("K"):
        multiplier, clean = 1e3,  clean[:-1]
    try:
        return float(clean) * multiplier
    except ValueError:
        return None


def _parse_impact(sentiment_td) -> str:
    """Derive 'low'/'medium'/'high' from bull-icon count in the sentiment cell."""
    if sentiment_td is None:
        return "low"
    colored = 0
    for icon in sentiment_td.find_all("i"):
        classes = icon.get("class") or []
        class_str = " ".join(classes).lower()
        # Only non-empty, non-gray class strings count toward impact
        if class_str and "gray" not in class_str:
            colored += 1
    if colored >= 3:
        return "high"
    if colored == 2:
        return "medium"
    return "low"


# ── HTML parsing ───────────────────────────────────────────────────────────────

def _parse_calendar_html(html: str) -> list[dict]:
    """
    Parse the investing.com calendar page and return a flat list of raw event dicts.
    Only major-currency events are included.
    """
    soup = BeautifulSoup(html, "lxml")
    events: list[dict] = []
    current_date_str: str | None = None

    for row in soup.find_all("tr"):
        classes: list[str] = row.get("class", [])

        # ── Date header rows ──
        if "theDay" in classes:
            span = row.find("span", class_="theDay")
            if span:
                current_date_str = span.get_text(strip=True)
            continue

        if "js-event-item" not in classes:
            continue

        # ── Datetime ──
        raw_dt = row.get("data-event-datetime")   # "2024/01/15 13:30:00"
        if raw_dt:
            try:
                event_dt = datetime.strptime(raw_dt, "%Y/%m/%d %H:%M:%S").replace(
                    tzinfo=timezone.utc
                )
            except ValueError:
                continue
        elif current_date_str:
            time_td = row.find("td", class_="time")
            if not time_td:
                continue
            try:
                day = datetime.strptime(current_date_str, "%A, %B %d, %Y").date()
                t   = datetime.strptime(time_td.get_text(strip=True), "%H:%M").time()
                event_dt = datetime.combine(day, t, tzinfo=timezone.utc)
            except ValueError:
                continue
        else:
            continue

        # ── Currency — skip non-major ──
        flag_td  = row.find("td", class_="flagCur")
        currency = flag_td.get_text(strip=True).upper() if flag_td else ""
        if currency not in MAJOR_CURRENCIES:
            continue

        # ── Impact ──
        impact = _parse_impact(row.find("td", class_="sentiment"))

        # ── Event name ──
        event_td   = row.find("td", class_="event")
        event_name = ""
        if event_td:
            a = event_td.find("a")
            event_name = (a or event_td).get_text(strip=True)

        # ── Numeric cells ──
        def _cell(cls: str) -> float | None:
            td = row.find("td", class_=cls)
            return _parse_float(td.get_text(strip=True) if td else None)

        events.append({
            "datetime_utc": event_dt.isoformat(),
            "currency":     currency,
            "event_name":   event_name,
            "impact":       impact,
            "actual":       _cell("act"),
            "forecast":     _cell("fore"),
            "previous":     _cell("prev"),
        })

    return events


# ── Scraping ───────────────────────────────────────────────────────────────────

def _scrape_calendar() -> list[dict] | None:
    """
    Open the investing.com economic calendar, switch to "This Week" view,
    and return parsed event dicts. Returns None on any failure.
    """
    _ensure_driver()
    try:
        _driver.get(CALENDAR_URL)
        if not _wait_cf_clear():
            logger.warning("CF timeout on %s", CALENDAR_URL)
            return None

        # Set UTC timezone so data-event-datetime values are UTC
        try:
            _driver.add_cookie({"name": "tz", "value": "UTC", "domain": ".investing.com"})
            _driver.refresh()
            if not _wait_cf_clear():
                return None
        except Exception:
            pass   # Cookie failed — continue with whatever timezone is set

        # Click "This Week" to widen the event window
        for selector in _WEEK_SELECTORS:
            try:
                btn = WebDriverWait(_driver, 8).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
                btn.click()
                time.sleep(random.uniform(1.5, 2.5))
                break
            except Exception:
                continue

        # Wait for at least one event row to appear
        try:
            WebDriverWait(_driver, PAGE_TIMEOUT).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "tr.js-event-item"))
            )
        except TimeoutException:
            logger.warning("Timed out waiting for js-event-item rows")
            return None

        html = _driver.page_source
        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
        return _parse_calendar_html(html)

    except WebDriverException as exc:
        msg = (exc.msg or str(exc))[:120]
        logger.warning("WebDriverException scraping calendar: %s", msg)
        return None


# ── Cache ──────────────────────────────────────────────────────────────────────

def _load_cache(require_fresh: bool = True) -> dict | None:
    """Load the local cache. Returns None if missing, unreadable, or stale (when require_fresh)."""
    if not os.path.exists(CACHE_PATH):
        return None
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            cached = json.load(f)
        if require_fresh:
            fetched_at = datetime.fromisoformat(
                cached.get("fetched_at", "1970-01-01T00:00:00+00:00")
            )
            age = (datetime.now(timezone.utc) - fetched_at).total_seconds()
            if age > CACHE_TTL_SECONDS:
                return None
        return cached
    except Exception:
        return None


def _save_cache(fetched_at: str, raw_events: list[dict]) -> None:
    try:
        with open(CACHE_PATH, "w", encoding="utf-8") as f:
            json.dump({"fetched_at": fetched_at, "_raw_events": raw_events}, f, indent=2)
    except Exception as exc:
        logger.warning("Failed to save event cache: %s", exc)


# ── Business logic ─────────────────────────────────────────────────────────────

def _build_result(
    raw_events: list[dict],
    lookahead_hours: int,
    currencies: list[str] | None,
    fetched_at: str,
) -> CalendarResult:
    now              = datetime.now(timezone.utc)
    cutoff           = now + timedelta(hours=lookahead_hours)
    filter_set       = {c.upper() for c in currencies} if currencies else MAJOR_CURRENCIES

    events: list[EconomicEvent] = []
    for ev in raw_events:
        currency = ev.get("currency", "").upper()
        if currency not in filter_set:
            continue
        try:
            dt = datetime.fromisoformat(ev["datetime_utc"])
        except (ValueError, KeyError):
            continue
        if not (now <= dt <= cutoff):
            continue
        hours_until = (dt - now).total_seconds() / 3600
        events.append({
            "datetime_utc": ev["datetime_utc"],
            "currency":     currency,
            "event_name":   ev.get("event_name", ""),
            "impact":       ev.get("impact", "low"),
            "previous":     ev.get("previous"),
            "forecast":     ev.get("forecast"),
            "actual":       ev.get("actual"),
            "hours_until":  round(hours_until, 2),
        })

    events.sort(key=lambda e: e["datetime_utc"])

    high_hours  = [e["hours_until"] for e in events if e["impact"] == "high"]
    blocking    = min(high_hours, default=float("inf"))
    no_blocker  = float(lookahead_hours + 1)   # sentinel: no high-impact found

    return {
        "fetched_at":                  fetched_at,
        "lookahead_hours":             lookahead_hours,
        "events":                      events,
        "blocking_event_within_hours": blocking if blocking != float("inf") else no_blocker,
        "should_block_trade":          blocking <= BLOCK_HORIZON_HOURS,
    }


# ── Public API ─────────────────────────────────────────────────────────────────

def fetch_economic_events(
    lookahead_hours: int = 72,
    currencies: list[str] | None = None,
    min_impact: str = "high",
) -> CalendarResult:
    """
    Return upcoming economic events for the given lookahead window.

    Parameters
    ----------
    lookahead_hours : int
        How many hours ahead to include (default 72).
    currencies : list[str] | None
        ISO currency codes to filter (e.g. ["USD", "EUR"]).
        None means all 8 major currencies.
    min_impact : str
        Minimum impact level to include: "low" | "medium" | "high".

    Returns
    -------
    CalendarResult dict — never raises, falls back to cache or empty result.
    """
    fetched_at = datetime.now(timezone.utc).isoformat()

    # 1. Fresh cache hit — skip scraping entirely
    cached = _load_cache(require_fresh=True)
    if cached is not None:
        raw_events: list[dict] = cached.get("_raw_events", [])
        fetched_at = cached.get("fetched_at", fetched_at)
    else:
        # 2. Try live scraping
        raw_events_or_none = _scrape_calendar()
        if raw_events_or_none is not None:
            raw_events = raw_events_or_none
            _save_cache(fetched_at, raw_events)
        else:
            # 3. Stale cache fallback (scraping failed)
            stale = _load_cache(require_fresh=False)
            if stale is not None:
                logger.info("Scraping failed; serving stale cache")
                raw_events = stale.get("_raw_events", [])
                fetched_at = stale.get("fetched_at", fetched_at)
            else:
                # 4. Nothing available
                return {
                    "fetched_at":                  fetched_at,
                    "lookahead_hours":             lookahead_hours,
                    "events":                      [],
                    "blocking_event_within_hours": float(lookahead_hours + 1),
                    "should_block_trade":          False,
                    "error":                       "Scraping failed and no cache available",
                }

    min_rank = _IMPACT_RANK.get(min_impact.lower(), 2)
    filtered = [e for e in raw_events if _IMPACT_RANK.get(e.get("impact", "low"), 0) >= min_rank]

    return _build_result(filtered, lookahead_hours, currencies, fetched_at)


# ── LangChain tool ─────────────────────────────────────────────────────────────

@tool
def get_upcoming_events(currency: str, hours: int = 24) -> dict:
    """
    Return upcoming economic calendar events for a single currency.

    Backed by a local 1-hour cache. Triggers a live scrape only when the cache
    is expired. Use before opening a trade to assess news risk.

    Args:
        currency: ISO code of the currency to filter — one of USD, EUR, GBP,
                  JPY, AUD, CAD, CHF, NZD.
        hours: Look-ahead window in hours (1–168). Default 24.

    Returns a CalendarResult dict with fields: fetched_at, lookahead_hours,
    events (list), blocking_event_within_hours, should_block_trade.
    """
    return fetch_economic_events(
        lookahead_hours=max(1, min(hours, 168)),
        currencies=[currency.upper()],
        min_impact="low",   # expose all impacts so the LLM can reason about them
    )
