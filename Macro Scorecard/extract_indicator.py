"""
extract_indicator.py
--------------------
Fetches Actual / Forecast / Previous from investing.com using
undetected-chromedriver (Selenium) to bypass Cloudflare.

Single driver instance shared across all requests.
Sequential fetching — CF bypass works reliably this way.

Requirements:
    pip install selenium undetected-chromedriver beautifulsoup4 lxml
"""

import sys
import time
import random
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

# ── Config ────────────────────────────────────────────────────────────────────
HEADLESS     = False   # False = visible Chrome (helps with CF); set True once working
PAGE_TIMEOUT = 60      # seconds to wait for page data
CF_TIMEOUT   = 90      # seconds to wait for CF clearance
DELAY_MIN    = 1.5     # polite delay between requests
DELAY_MAX    = 3.0

# ── Driver singleton ──────────────────────────────────────────────────────────
_driver: uc.Chrome | None = None


def _start_driver():
    global _driver
    opts = uc.ChromeOptions()
    opts.add_argument('--no-sandbox')
    opts.add_argument('--disable-setuid-sandbox')
    opts.add_argument('--window-size=1366,768')
    opts.add_argument('--lang=en-US')
    if HEADLESS:
        opts.add_argument('--headless=new')
    _driver = uc.Chrome(options=opts, use_subprocess=True, version_main=145)
    _driver.implicitly_wait(0)


def close_driver():
    """Close the browser. Call after all fetches are done."""
    global _driver
    if _driver is not None:
        try:
            _driver.quit()
        except Exception:
            pass
        _driver = None


def _ensure_driver():
    global _driver
    if _driver is None:
        _start_driver()


# ── CF clearance wait ─────────────────────────────────────────────────────────
def _wait_cf_clear(timeout: int = CF_TIMEOUT) -> bool:
    """Wait until the Cloudflare 'Just a moment…' page is gone."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            title = _driver.title.lower()
        except WebDriverException:
            return False
        if 'just a moment' in title or 'please wait' in title:
            time.sleep(1.5)
            continue
        return True
    return False


# ── Fetch one page ────────────────────────────────────────────────────────────
def _fetch_page_html(url: str) -> str | None:
    _ensure_driver()
    try:
        _driver.get(url)

        # Wait for CF interstitial to clear
        if not _wait_cf_clear():
            print(f'  CF timeout: {url.split("/")[-1][:45]}')
            return None

        # Wait for the Actual/Forecast/Previous data block
        try:
            WebDriverWait(_driver, PAGE_TIMEOUT).until(
                EC.presence_of_element_located((By.XPATH, '//*[text()="Actual"]'))
            )
        except TimeoutException:
            pass  # Try to parse whatever is on the page

        return _driver.page_source

    except WebDriverException as exc:
        print(f'  Warning: {url.split("/")[-1][:45]}: {exc.msg[:80] if exc.msg else exc}')
        return None


# ── HTML parsing ──────────────────────────────────────────────────────────────
def find_indicator_div(soup: BeautifulSoup) -> dict | None:
    """
    Find the div containing 'Actual', 'Forecast', 'Previous' spans
    and return their values.
    """
    for actual_span in soup.find_all('span'):
        if actual_span.get_text(strip=True) != 'Actual':
            continue

        node = actual_span.parent
        for _ in range(8):
            if node is None or node.name != 'div':
                node = node.parent if node else None
                continue
            labels = [s.get_text(strip=True) for s in node.find_all('span')]
            if 'Forecast' in labels and 'Previous' in labels:
                break
            node = node.parent
        else:
            continue

        result = {}
        for label in ('Actual', 'Forecast', 'Previous'):
            lspan = next(
                (s for s in node.find_all('span') if s.get_text(strip=True) == label),
                None,
            )
            if lspan is None:
                continue
            vspan = lspan.parent.find('span', attrs={'dir': 'ltr'})
            if vspan:
                result[label.lower()] = vspan.get_text(strip=True)

        return result if result else None

    return None


# ── Public API ────────────────────────────────────────────────────────────────
def fetch_and_extract(url: str) -> dict | None:
    """Fetch one URL and extract data."""
    html = _fetch_page_html(url)
    result = find_indicator_div(BeautifulSoup(html, 'lxml')) if html else None
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
    return result


def fetch_all_concurrent(url_list: list[str],
                          max_concurrent: int = 1,
                          progress_callback=None) -> dict[str, dict | None]:
    """
    Fetch all URLs sequentially with a single shared driver.
    (max_concurrent kept for API compatibility but ignored.)
    """
    _ensure_driver()
    results = {}
    for url in url_list:
        result = fetch_and_extract(url)
        if progress_callback:
            progress_callback(url, result, None)
        results[url] = result
    return results


# ── CLI ───────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python extract_indicator.py <URL>')
        sys.exit(1)
    url = sys.argv[1]
    print(f'Fetching: {url}\n')
    try:
        data = fetch_and_extract(url)
        if data is None:
            print('Could not find Actual/Forecast/Previous on the page.')
        else:
            print(f"Actual:   {data.get('actual',   'N/A')}")
            print(f"Forecast: {data.get('forecast', 'N/A')}")
            print(f"Previous: {data.get('previous', 'N/A')}")
    finally:
        close_driver()
