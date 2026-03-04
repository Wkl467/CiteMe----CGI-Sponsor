"""
Tests for the Web_Scraper service package.

Workdir: backend/
Run with:  pytest services/Web_Scraper/test_scraper.py -v
"""

import pytest
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from Web_Scraper.site_rules import get_rule_for_url, FALLBACK_RULE, SiteRule
from Web_Scraper.parser import parse_html, ParsedContent
from Web_Scraper.anti_crawl import build_headers, get_random_user_agent
from Web_Scraper.scraper import scrape_url_sync, _validate_url


# ===========================================================================
# site_rules tests
# ===========================================================================

class TestSiteRules:
    """Test domain → rule matching."""

    def test_wikipedia(self):
        rule = get_rule_for_url("https://en.wikipedia.org/wiki/Python")
        assert rule.name == "Wikipedia"

    def test_bbc(self):
        rule = get_rule_for_url("https://www.bbc.com/news/some-article")
        assert rule.name == "BBC News"

    def test_bbc_subdomain(self):
        rule = get_rule_for_url("https://sport.bbc.co.uk/football")
        assert rule.name == "BBC News"

    def test_cnn(self):
        rule = get_rule_for_url("https://edition.cnn.com/world")
        assert rule.name == "CNN"

    def test_guardian(self):
        rule = get_rule_for_url("https://www.theguardian.com/uk-news/article")
        assert rule.name == "The Guardian"

    def test_medium(self):
        rule = get_rule_for_url("https://medium.com/@user/some-post")
        assert rule.name == "Medium"

    def test_stackoverflow(self):
        rule = get_rule_for_url("https://stackoverflow.com/questions/123")
        assert rule.name == "Stack Overflow"

    def test_github(self):
        rule = get_rule_for_url("https://github.com/user/repo")
        assert rule.name == "GitHub"

    def test_unknown_domain_returns_fallback(self):
        rule = get_rule_for_url("https://random-unknown-site.xyz/page")
        assert rule is FALLBACK_RULE

    def test_no_scheme(self):
        rule = get_rule_for_url("https://arxiv.org/abs/1234.5678")
        assert rule.name == "ArXiv"


# ===========================================================================
# parser tests
# ===========================================================================

SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head><title>Test Page</title></head>
<body>
  <nav>Navigation</nav>
  <article>
    <h1>Article Title</h1>
    <p>This is the first paragraph of the article content.</p>
    <p>This is the second paragraph with more details.</p>
    <p>And a third paragraph for good measure.</p>
  </article>
  <footer>Footer content</footer>
</body>
</html>
"""


class TestParser:
    """Test HTML parsing with rules."""

    def test_fallback_extracts_article(self):
        result = parse_html(SAMPLE_HTML, "https://example.com", FALLBACK_RULE)
        assert result.success is True
        assert "Article Title" in result.title
        assert "first paragraph" in result.content
        assert len(result.paragraphs) >= 2

    def test_empty_html(self):
        result = parse_html("", "https://example.com", FALLBACK_RULE)
        assert result.success is False

    def test_removes_nav_and_footer(self):
        result = parse_html(SAMPLE_HTML, "https://example.com", FALLBACK_RULE)
        assert "Navigation" not in result.content
        assert "Footer content" not in result.content

    def test_wikipedia_rule(self):
        wiki_html = """
        <html><head><title>Test - Wikipedia</title></head><body>
        <h1 id="firstHeading">Python (programming language)</h1>
        <div id="mw-content-text"><div class="mw-parser-output">
            <p>Python is a high-level general-purpose programming language.</p>
            <p>Its design philosophy emphasises code readability.</p>
        </div></div>
        </body></html>
        """
        rule = get_rule_for_url("https://en.wikipedia.org/wiki/Python")
        result = parse_html(wiki_html, "https://en.wikipedia.org/wiki/Python", rule)
        assert result.success is True
        assert "Python (programming language)" in result.title
        assert "high-level" in result.content


# ===========================================================================
# anti_crawl tests
# ===========================================================================

class TestAntiCrawl:
    """Test anti-crawl utilities."""

    def test_random_user_agent_not_empty(self):
        ua = get_random_user_agent()
        assert ua and len(ua) > 20

    def test_headers_contain_essential_keys(self):
        headers = build_headers(url="https://example.com")
        assert "User-Agent" in headers
        assert "Accept" in headers
        assert "Accept-Language" in headers

    def test_headers_custom_ua(self):
        headers = build_headers(user_agent="CustomBot/1.0")
        assert headers["User-Agent"] == "CustomBot/1.0"


# ===========================================================================
# URL validation tests
# ===========================================================================

class TestURLValidation:
    """Test URL validation logic."""

    def test_valid_url(self):
        assert _validate_url("https://example.com/page") == "https://example.com/page"

    def test_adds_scheme(self):
        assert _validate_url("example.com/page").startswith("https://")

    def test_invalid_url_raises(self):
        with pytest.raises(ValueError):
            _validate_url("not a url at all !!!")

    def test_strips_whitespace(self):
        assert _validate_url("  https://example.com  ") == "https://example.com"


# ===========================================================================
# Integration test (with mocked HTTP)
# ===========================================================================

class TestScrapeIntegration:
    """Integration test using a mocked HTTP response."""

    @patch("Web_Scraper.scraper.fetch_page")
    def test_scrape_url_sync_with_mock(self, mock_fetch):
        mock_response = MagicMock()
        mock_response.text = SAMPLE_HTML
        mock_fetch.return_value = mock_response

        result = scrape_url_sync("https://example.com/article", delay=False)
        assert result.success is True
        assert "Article Title" in result.title
        assert "first paragraph" in result.content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
