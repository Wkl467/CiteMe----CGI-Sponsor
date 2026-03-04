"""
Anti-crawl countermeasures module.

Provides rotating User-Agents, realistic request headers, random delays,
retry logic with exponential backoff, and optional proxy support.
"""

import random
import time
import logging
from typing import Optional, Dict

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# User-Agent pools
# ---------------------------------------------------------------------------

DESKTOP_USER_AGENTS = [
    # Chrome on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    # Chrome on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    # Firefox on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0",
    # Firefox on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:133.0) Gecko/20100101 Firefox/133.0",
    # Safari on macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Safari/605.1.15",
    # Edge on Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
    # Chrome on Linux
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    # Firefox on Linux
    "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0",
]

MOBILE_USER_AGENTS = [
    # Chrome on Android
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
    # Safari on iOS
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Mobile/15E148 Safari/604.1",
    # Samsung Browser
    "Mozilla/5.0 (Linux; Android 14; SM-S928B) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/26.0 Chrome/122.0.0.0 Mobile Safari/537.36",
]

ALL_USER_AGENTS = DESKTOP_USER_AGENTS + MOBILE_USER_AGENTS

# ---------------------------------------------------------------------------
# Accept-Language pools
# ---------------------------------------------------------------------------

ACCEPT_LANGUAGES = [
    "en-US,en;q=0.9",
    "en-GB,en;q=0.9",
    "en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7",
    "en,zh-CN;q=0.9,zh;q=0.8",
    "en-US,en;q=0.8,fr;q=0.6",
    "en-US,en;q=0.9,de;q=0.7",
]

# ---------------------------------------------------------------------------
# Referer templates
# ---------------------------------------------------------------------------

REFERERS = [
    "https://www.google.com/",
    "https://www.google.com/search?q=",
    "https://www.bing.com/search?q=",
    "https://duckduckgo.com/",
    "https://search.yahoo.com/",
    "",  # Sometimes no referer is more natural
]


def get_random_user_agent(mobile: bool = False) -> str:
    """Return a random User-Agent string."""
    pool = MOBILE_USER_AGENTS if mobile else DESKTOP_USER_AGENTS
    return random.choice(pool)


def build_headers(
    url: str = "",
    user_agent: Optional[str] = None,
    referer: Optional[str] = None,
    extra_headers: Optional[Dict[str, str]] = None,
) -> Dict[str, str]:
    """
    Build a realistic set of HTTP request headers.

    Parameters
    ----------
    url : str
        Target URL (used to derive Host / Origin when needed).
    user_agent : str, optional
        Override User-Agent. Random one chosen if not provided.
    referer : str, optional
        Override Referer. Random one chosen if not provided.
    extra_headers : dict, optional
        Additional headers to merge in.

    Returns
    -------
    dict
        Header dictionary ready for requests.get / requests.Session.
    """
    ua = user_agent or get_random_user_agent()
    ref = referer if referer is not None else random.choice(REFERERS)

    headers = {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": random.choice(ACCEPT_LANGUAGES),
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "cross-site" if ref else "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }

    if ref:
        headers["Referer"] = ref

    if extra_headers:
        headers.update(extra_headers)

    return headers


def random_delay(min_seconds: float = 0.5, max_seconds: float = 2.0) -> None:
    """Sleep for a random duration to mimic human browsing behaviour."""
    delay = random.uniform(min_seconds, max_seconds)
    logger.debug(f"Sleeping for {delay:.2f}s")
    time.sleep(delay)


def create_session(
    max_retries: int = 3,
    backoff_factor: float = 0.5,
    proxy: Optional[str] = None,
    timeout: int = 15,
) -> requests.Session:
    """
    Create a requests.Session with retry logic and optional proxy.

    Parameters
    ----------
    max_retries : int
        Number of retries on transient errors.
    backoff_factor : float
        Exponential backoff factor between retries.
    proxy : str, optional
        HTTP/HTTPS proxy URL, e.g. "http://127.0.0.1:7890".
    timeout : int
        Default request timeout in seconds (stored on session object).

    Returns
    -------
    requests.Session
    """
    session = requests.Session()

    retry_strategy = Retry(
        total=max_retries,
        backoff_factor=backoff_factor,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD"],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    if proxy:
        session.proxies = {
            "http": proxy,
            "https": proxy,
        }

    # Store timeout as a custom attribute for convenience
    session.timeout = timeout  # type: ignore[attr-defined]

    return session


def fetch_page(
    url: str,
    session: Optional[requests.Session] = None,
    timeout: int = 15,
    delay: bool = True,
    **header_kwargs,
) -> requests.Response:
    """
    Fetch a web page with anti-crawl protections applied.

    Parameters
    ----------
    url : str
        Target URL to fetch.
    session : requests.Session, optional
        Reusable session. A new one is created if not provided.
    timeout : int
        Request timeout in seconds.
    delay : bool
        Whether to add a random delay before the request.
    **header_kwargs
        Forwarded to build_headers().

    Returns
    -------
    requests.Response

    Raises
    ------
    requests.HTTPError
        If the response status code indicates failure and retries are exhausted.
    """
    if delay:
        random_delay()

    sess = session or create_session(timeout=timeout)
    headers = build_headers(url=url, **header_kwargs)

    logger.info(f"Fetching URL: {url}")
    response = sess.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()

    # Detect and log encoding
    if response.encoding and response.encoding.lower() == "iso-8859-1":
        # requests falls back to ISO-8859-1 for text/html; try to detect real encoding
        response.encoding = response.apparent_encoding

    logger.info(f"Fetched {url} — status {response.status_code}, length {len(response.text)}")
    return response
