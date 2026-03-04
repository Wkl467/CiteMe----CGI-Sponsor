"""
HTML parser that applies SiteRule selectors to extract structured content.

Supports both CSS selectors (via BeautifulSoup) and XPath (via lxml) with
automatic fallback between them.
"""

import re
import logging
from typing import Optional, List
from dataclasses import dataclass, field

from bs4 import BeautifulSoup, Tag, NavigableString

from .site_rules import SiteRule, FALLBACK_RULE

logger = logging.getLogger(__name__)

# Optional lxml import for XPath support
try:
    from lxml import html as lxml_html

    LXML_AVAILABLE = True
except ImportError:
    LXML_AVAILABLE = False
    logger.info("lxml not installed — XPath selectors will be skipped")


@dataclass
class ParsedContent:
    """Structured result of page extraction."""

    url: str = ""
    title: str = ""
    content: str = ""
    author: str = ""
    date: str = ""
    rule_used: str = ""
    success: bool = False
    error: str = ""
    # Preserve a list of paragraphs for downstream consumers that need them
    paragraphs: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

_WHITESPACE_RE = re.compile(r"\s+")


def _clean_text(text: str) -> str:
    """Collapse whitespace and strip leading/trailing blanks."""
    return _WHITESPACE_RE.sub(" ", text).strip()


def _try_css_selectors(soup: BeautifulSoup, selectors: List[str]) -> Optional[Tag]:
    """
    Try a list of CSS selectors in order.
    Return the first matching element, or None.
    """
    for sel in selectors:
        # Special handling for <meta> tags — return their content attribute
        try:
            el = soup.select_one(sel)
        except Exception as exc:
            logger.debug(f"CSS selector failed: {sel!r} — {exc}")
            continue
        if el is not None:
            return el
    return None


def _try_css_selectors_all(soup: BeautifulSoup, selectors: List[str]) -> List[Tag]:
    """
    Try a list of CSS selectors in order.
    Return all matching elements from the first selector that matches.
    """
    for sel in selectors:
        try:
            elements = soup.select(sel)
        except Exception as exc:
            logger.debug(f"CSS selector failed: {sel!r} — {exc}")
            continue
        if elements:
            return elements
    return []


def _try_xpath(html_text: str, xpaths: List[str]) -> Optional[str]:
    """
    Try a list of XPath expressions; return text from the first match.
    """
    if not LXML_AVAILABLE or not xpaths:
        return None

    try:
        tree = lxml_html.fromstring(html_text)
    except Exception as exc:
        logger.debug(f"lxml parse failed: {exc}")
        return None

    for xpath in xpaths:
        try:
            results = tree.xpath(xpath)
        except Exception as exc:
            logger.debug(f"XPath failed: {xpath!r} — {exc}")
            continue
        if results:
            # Results could be Elements or strings (when xpath targets @attr)
            if isinstance(results[0], str):
                return _clean_text(results[0])
            text = results[0].text_content()
            return _clean_text(text) if text else None
    return None


def _extract_meta(soup: BeautifulSoup, selectors: List[str]) -> str:
    """Extract text from a <meta> tag's ``content`` attribute, or regular text."""
    for sel in selectors:
        try:
            el = soup.select_one(sel)
        except Exception:
            continue
        if el is None:
            continue
        # <meta> tag
        if el.name == "meta":
            return _clean_text(el.get("content", ""))
        # <time> tag — prefer datetime attribute
        if el.name == "time" and el.get("datetime"):
            return _clean_text(el["datetime"])
        return _clean_text(el.get_text())
    return ""


def _get_text_blocks(tag: Tag) -> List[str]:
    """
    Extract meaningful text blocks (paragraphs) from a BS4 Tag.
    Returns a list of cleaned paragraph strings.
    """
    blocks: List[str] = []

    # Prefer <p> tags first
    paragraphs = tag.find_all("p")
    if paragraphs:
        for p in paragraphs:
            text = _clean_text(p.get_text())
            if text and len(text) > 15:  # Skip very short fragments
                blocks.append(text)
    else:
        # Fall back to direct text extraction from div/section children
        for child in tag.children:
            if isinstance(child, NavigableString):
                text = _clean_text(str(child))
                if text and len(text) > 15:
                    blocks.append(text)
            elif isinstance(child, Tag):
                text = _clean_text(child.get_text())
                if text and len(text) > 15:
                    blocks.append(text)

    return blocks


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_html(
    html_text: str,
    url: str,
    rule: SiteRule,
) -> ParsedContent:
    """
    Parse raw HTML using the given SiteRule.

    Parameters
    ----------
    html_text : str
        Raw HTML content.
    url : str
        The original URL (stored in the result).
    rule : SiteRule
        Extraction rule to apply.

    Returns
    -------
    ParsedContent
    """
    result = ParsedContent(url=url, rule_used=rule.name or "unknown")

    try:
        soup = BeautifulSoup(html_text, "html.parser")
    except Exception as exc:
        result.error = f"HTML parsing failed: {exc}"
        return result

    # ----- Remove unwanted elements -----
    for sel in rule.remove_css:
        for el in soup.select(sel):
            el.decompose()
    # Also always strip script / style
    for tag_name in ("script", "style", "noscript"):
        for el in soup.find_all(tag_name):
            el.decompose()

    # ----- Title -----
    title_el = _try_css_selectors(soup, rule.title_css)
    if title_el:
        if title_el.name == "meta":
            result.title = _clean_text(title_el.get("content", ""))
        else:
            result.title = _clean_text(title_el.get_text())

    if not result.title and rule.title_xpath:
        result.title = _try_xpath(html_text, rule.title_xpath) or ""

    # Last resort: <title> tag
    if not result.title:
        title_tag = soup.find("title")
        if title_tag:
            result.title = _clean_text(title_tag.get_text())

    # ----- Content -----
    content_elements = _try_css_selectors_all(soup, rule.content_css)
    if content_elements:
        all_blocks: List[str] = []
        for el in content_elements:
            all_blocks.extend(_get_text_blocks(el))
        if not all_blocks:
            # Fallback: get all text directly
            all_blocks = [_clean_text(el.get_text()) for el in content_elements if _clean_text(el.get_text())]
        result.paragraphs = all_blocks
        result.content = "\n\n".join(all_blocks)

    # XPath fallback for content
    if not result.content and rule.content_xpath:
        xpath_text = _try_xpath(html_text, rule.content_xpath)
        if xpath_text:
            result.content = xpath_text
            result.paragraphs = [xpath_text]

    # If still empty, try the fallback rule (only when not already using it)
    if not result.content and rule is not FALLBACK_RULE:
        logger.info(f"Site rule '{rule.name}' yielded no content, trying fallback")
        return parse_html(html_text, url, FALLBACK_RULE)

    # Ultra-fallback: grab all <p> tags in the page
    if not result.content:
        paragraphs = soup.find_all("p")
        blocks = [_clean_text(p.get_text()) for p in paragraphs if len(_clean_text(p.get_text())) > 20]
        if blocks:
            result.paragraphs = blocks
            result.content = "\n\n".join(blocks)

    # ----- Author -----
    result.author = _extract_meta(soup, rule.author_css)

    # ----- Date -----
    result.date = _extract_meta(soup, rule.date_css)

    result.success = bool(result.content)
    if not result.success:
        result.error = "No content could be extracted from the page"

    return result
