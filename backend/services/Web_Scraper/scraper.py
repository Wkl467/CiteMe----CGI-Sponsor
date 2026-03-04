"""
Web Scraper — main entry point.

Provides ``scrape_url`` (async) and ``scrape_url_sync`` functions that:

1. Validate the URL.
2. Determine the appropriate SiteRule.
3. Fetch the page with anti-crawl protections.
4. Parse and return structured content as a ``ParsedContent`` object.

Usage
-----
Async (in FastAPI / asyncio context)::

    from services.Web_Scraper import scrape_url

    result = await scrape_url("https://en.wikipedia.org/wiki/Python_(programming_language)")
    if result.success:
        print(result.title, result.content[:200])

Synchronous::

    from services.Web_Scraper import scrape_url_sync

    result = scrape_url_sync("https://www.bbc.com/news/some-article")
"""

import asyncio
import logging
import re
from typing import Optional
from urllib.parse import urlparse

from .anti_crawl import create_session, fetch_page
from .site_rules import get_rule_for_url
from .parser import parse_html, ParsedContent

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# URL validation
# ---------------------------------------------------------------------------

_URL_RE = re.compile(
    r"^https?://"                # scheme
    r"(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}"  # domain
    r"(?::\d+)?"                 # optional port
    r"(?:/[^\s]*)?$"             # path
)


def _validate_url(url: str) -> str:
    """
    Minimal URL validation and normalisation.

    Raises ValueError for clearly invalid URLs.
    """
    url = url.strip()

    # Auto-add scheme if missing
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    if not parsed.netloc:
        raise ValueError(f"Invalid URL (no host): {url}")

    # Basic sanity checks
    if not _URL_RE.match(url):
        raise ValueError(f"URL format not recognised: {url}")

    return url


# ---------------------------------------------------------------------------
# Core scrape logic (synchronous)
# ---------------------------------------------------------------------------

def _scrape(
    url: str,
    timeout: int = 15,
    proxy: Optional[str] = None,
    delay: bool = True,
) -> ParsedContent:
    """
    Internal synchronous scrape implementation.

    Parameters
    ----------
    url : str
        Target URL.
    timeout : int
        HTTP request timeout in seconds.
    proxy : str, optional
        Proxy server URL.
    delay : bool
        Whether to add a random delay before fetching.

    Returns
    -------
    ParsedContent
    """
    # 1. Validate URL
    try:
        url = _validate_url(url)
    except ValueError as exc:
        return ParsedContent(url=url, error=str(exc))

    # 2. Determine rule
    rule = get_rule_for_url(url)
    logger.info(f"Using rule '{rule.name}' for {url}")

    # 3. Fetch page
    session = create_session(proxy=proxy, timeout=timeout)
    try:
        response = fetch_page(url, session=session, timeout=timeout, delay=delay)
    except Exception as exc:
        logger.error(f"Failed to fetch {url}: {exc}")
        return ParsedContent(url=url, rule_used=rule.name, error=f"Fetch failed: {exc}")

    # 4. Parse
    result = parse_html(response.text, url=url, rule=rule)
    return result


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

async def scrape_url(
    url: str,
    timeout: int = 15,
    proxy: Optional[str] = None,
    delay: bool = True,
) -> ParsedContent:
    """
    Asynchronously scrape a URL and return extracted content.

    This wraps the synchronous HTTP call in a thread to avoid blocking the
    event loop.

    Parameters
    ----------
    url : str
        The web page URL to scrape.
    timeout : int
        HTTP timeout in seconds (default 15).
    proxy : str, optional
        Optional proxy URL (e.g. ``"http://127.0.0.1:7890"``).
    delay : bool
        Add a random delay before the request (default True).

    Returns
    -------
    ParsedContent
        Structured extraction result with ``success``, ``title``, ``content``,
        ``author``, ``date``, ``paragraphs``, etc.

    Example
    -------
    >>> result = await scrape_url("https://en.wikipedia.org/wiki/Python_(programming_language)")
    >>> result.success
    True
    >>> result.title
    'Python (programming language)'
    """
    return await asyncio.to_thread(_scrape, url, timeout, proxy, delay)


def scrape_url_sync(
    url: str,
    timeout: int = 15,
    proxy: Optional[str] = None,
    delay: bool = True,
) -> ParsedContent:
    """
    Synchronous version of :func:`scrape_url`.

    Suitable for CLI scripts or non-async contexts.
    """
    return _scrape(url, timeout, proxy, delay)
