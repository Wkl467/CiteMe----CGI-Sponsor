"""
Site-specific extraction rules for common websites.

Each rule set defines CSS selectors (and optionally XPath expressions) for
extracting the title, main content, author, publish date, and elements to
remove before extraction (ads, navigation bars, sidebars, etc.).

A fallback rule set covers generic HTML structures.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)


@dataclass
class SiteRule:
    """
    Extraction rule for a single website or group of websites.

    Attributes
    ----------
    name : str
        Human-readable rule name (e.g. "Wikipedia").
    domains : list[str]
        Domain patterns to match (without www. prefix).
    title_css : list[str]
        CSS selectors for the article title, tried in order.
    content_css : list[str]
        CSS selectors for the main content area, tried in order.
    author_css : list[str]
        CSS selectors for author information.
    date_css : list[str]
        CSS selectors for publication date.
    remove_css : list[str]
        CSS selectors for elements to strip before extraction.
    title_xpath : list[str]
        XPath expressions for the title (fallback after CSS).
    content_xpath : list[str]
        XPath expressions for the content (fallback after CSS).
    """

    name: str = ""
    domains: List[str] = field(default_factory=list)
    title_css: List[str] = field(default_factory=list)
    content_css: List[str] = field(default_factory=list)
    author_css: List[str] = field(default_factory=list)
    date_css: List[str] = field(default_factory=list)
    remove_css: List[str] = field(default_factory=list)
    title_xpath: List[str] = field(default_factory=list)
    content_xpath: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Common website rules
# ---------------------------------------------------------------------------

SITE_RULES: List[SiteRule] = [
    # ------------------------------------------------------------------
    # Wikipedia
    # ------------------------------------------------------------------
    SiteRule(
        name="Wikipedia",
        domains=["wikipedia.org", "en.wikipedia.org", "zh.wikipedia.org"],
        title_css=["#firstHeading", "h1.firstHeading"],
        content_css=["#mw-content-text .mw-parser-output"],
        author_css=[],  # Wikipedia has no single author
        date_css=["#footer-info-lastmod"],
        remove_css=[
            ".mw-editsection", ".reference", ".reflist",
            ".navbox", ".vertical-navbox", ".sistersitebox",
            ".metadata", ".ambox", ".dmbox", ".tmbox",
            ".infobox", "#toc", ".toc", ".thumb",
            "table.wikitable", "sup.reference", ".mw-empty-elt",
            "style", "script",
        ],
    ),

    # ------------------------------------------------------------------
    # BBC News
    # ------------------------------------------------------------------
    SiteRule(
        name="BBC News",
        domains=["bbc.com", "bbc.co.uk"],
        title_css=["h1#main-heading", "h1[id='main-heading']", "header h1"],
        content_css=[
            "#main-content",
            "article[data-component='text-block']",
            "article .ssrcss-pv1fh0-ArticleWrapper",
            "article div[data-component='text-block']",
            "article .article__body-content",
            ".story-body__inner",
        ],
        author_css=[".ssrcss-68pt20-Text-TextContributorName", ".byline__name"],
        date_css=["time[data-testid='timestamp']", "time[datetime]"],
        remove_css=[
            "nav", "footer", ".ssrcss-1drmwog-Advertisement",
            "[data-component='links-block']",
            "[data-component='image-block']",
            ".media-player", "figure","img"
        ],
    ),

    # ------------------------------------------------------------------
    # CNN
    # ------------------------------------------------------------------
    SiteRule(
        name="CNN",
        domains=["cnn.com", "edition.cnn.com"],
        title_css=["h1.headline__text", "h1[data-editable='headlineText']", ".pg-headline"],
        content_css=[
            ".article__content",
            ".article__main",
            ".zn-body__paragraph",
            "[class*='article__content']",
            ".l-container .zn-body-text",
        ],
        author_css=[".byline__name", ".metadata__byline__author"],
        date_css=[".timestamp", ".update-time"],
        remove_css=[
            ".ad", ".video-player", ".related-content",
            "nav", "footer", ".el__embedded",
        ],
    ),

    # ------------------------------------------------------------------
    # Reuters
    # ------------------------------------------------------------------
    SiteRule(
        name="Reuters",
        domains=["reuters.com"],
        title_css=[
            "h1[data-testid='Heading']",
            "article header h1",
            ".article-header h1",
        ],
        content_css=[
            "article .article-body__content",
            "article [data-testid*='paragraph']",
            ".StandardArticleBody_body",
        ],
        author_css=["[data-testid='AuthorName']", ".BylineBar_byline a"],
        date_css=["time[datetime]", "[data-testid='Body'] time"],
        remove_css=[
            ".ad-container", "aside", "figure", "nav", "footer",
            ".trust-badge", "[data-testid='RelatedContent']",
        ],
    ),

    # ------------------------------------------------------------------
    # The Guardian
    # ------------------------------------------------------------------
    SiteRule(
        name="The Guardian",
        domains=["theguardian.com"],
        title_css=[
            "h1[data-gu-name='headline']",
            ".content__headline",
            "article header h1",
        ],
        content_css=[
            "#maincontent",
            ".article-body-commercial-selector",
            ".content__article-body",
        ],
        author_css=["a[rel='author']", ".byline"],
        date_css=["time[datetime]", ".content__dateline time"],
        remove_css=[
            ".ad-slot", "aside", ".submeta", "figure",
            ".block-share", ".content__meta-container",
        ],
    ),

    # ------------------------------------------------------------------
    # The New York Times
    # ------------------------------------------------------------------
    SiteRule(
        name="New York Times",
        domains=["nytimes.com"],
        title_css=[
            "h1[data-testid='headline']",
            "h1[class*='headline']",
            "article header h1",
        ],
        content_css=[
            "section[name='articleBody']",
            "article[id='story']",
            ".StoryBodyCompanionColumn",
        ],
        author_css=["span[class*='byline']", ".last-byline"],
        date_css=["time[datetime]"],
        remove_css=[
            "aside", "nav", "footer", ".ad",
            "[data-testid='photoviewer-wrapper']",
            "[role='complementary']",
        ],
    ),

    # ------------------------------------------------------------------
    # Medium
    # ------------------------------------------------------------------
    SiteRule(
        name="Medium",
        domains=["medium.com", "towardsdatascience.com", "betterprogramming.pub"],
        title_css=["h1", "article h1"],
        content_css=[
            "article section",
            "article",
        ],
        author_css=["a[data-testid='authorName']", "a[rel='author']"],
        date_css=["span[data-testid='storyPublishDate']", "time"],
        remove_css=[
            "nav", "footer", "[aria-label='responses']",
            ".metabar", ".postActions",
        ],
    ),

    # ------------------------------------------------------------------
    # Associated Press (AP News)
    # ------------------------------------------------------------------
    SiteRule(
        name="AP News",
        domains=["apnews.com"],
        title_css=["h1[class*='headline']", "div.Article h1"],
        content_css=[
            ".Article .RichTextStoryBody",
            "div[data-key='article-body']",
            ".article-body",
        ],
        author_css=[".Component-bylines a", ".bylines a"],
        date_css=["span[data-key='timestamp']", ".Timestamp"],
        remove_css=["aside", ".ad", "figure", "nav", "footer"],
    ),

    # ------------------------------------------------------------------
    # Washington Post
    # ------------------------------------------------------------------
    SiteRule(
        name="Washington Post",
        domains=["washingtonpost.com"],
        title_css=["h1[data-qa='headline']", "#main-content h1"],
        content_css=[
            "article .article-body",
            ".teaser-content",
        ],
        author_css=["a.author-name", "[data-qa='author-name']"],
        date_css=["span.display-date", "time[datetime]"],
        remove_css=[
            ".ad", "aside", "figure", "nav", "footer",
        ],
    ),

    # ------------------------------------------------------------------
    # ArXiv (preprints)
    # ------------------------------------------------------------------
    SiteRule(
        name="ArXiv",
        domains=["arxiv.org"],
        title_css=["h1.title", ".title.mathjax"],
        content_css=[
            ".abstract",
            "blockquote.abstract",
        ],
        author_css=[".authors a", ".authors"],
        date_css=[".dateline"],
        remove_css=[
            "nav", "footer", "#header", ".extra-services",
        ],
    ),

    # ------------------------------------------------------------------
    # GitHub (README / issues / discussions)
    # ------------------------------------------------------------------
    SiteRule(
        name="GitHub",
        domains=["github.com"],
        title_css=[
            "article h1",
            ".markdown-title",
            ".js-issue-title",
            "h1 strong a",
        ],
        content_css=[
            "article.markdown-body",
            ".comment-body",
            ".readme .markdown-body",
        ],
        author_css=[".author", "a.author"],
        date_css=["relative-time[datetime]"],
        remove_css=[
            "nav", "footer", ".Header", ".js-repo-nav",
            ".file-navigation", ".Box-row",
        ],
    ),

    # ------------------------------------------------------------------
    # Stack Overflow
    # ------------------------------------------------------------------
    SiteRule(
        name="Stack Overflow",
        domains=["stackoverflow.com", "stackexchange.com"],
        title_css=["h1 a.question-hyperlink", "#question-header h1"],
        content_css=[
            ".question .s-prose",
            ".answercell .s-prose",
            ".post-text",
        ],
        author_css=[".user-details a", ".user-info .user-details a"],
        date_css=[".relativetime", "time[datetime]"],
        remove_css=[
            "nav", "footer", ".js-post-menu", ".post-taglist",
            ".user-info", "aside",
        ],
    ),
]

# ---------------------------------------------------------------------------
# Fallback rule — used when no site-specific rule matches
# ---------------------------------------------------------------------------

FALLBACK_RULE = SiteRule(
    name="Fallback (generic)",
    domains=[],
    title_css=[
        "h1",
        "article h1",
        "header h1",
        ".post-title",
        ".entry-title",
        ".article-title",
        "meta[property='og:title']",
    ],
    content_css=[
        "article",
        '[role="main"]',
        "main",
        ".post-content",
        ".entry-content",
        ".article-content",
        ".article-body",
        ".story-body",
        "#content",
        ".content",
    ],
    author_css=[
        "a[rel='author']",
        ".author",
        ".byline",
        "meta[name='author']",
    ],
    date_css=[
        "time[datetime]",
        "meta[property='article:published_time']",
        ".publish-date",
        ".post-date",
    ],
    remove_css=[
        "script", "style", "noscript",
        "nav", "footer", "header",
        "aside", ".sidebar", "#sidebar",
        ".ad", ".ads", ".advertisement",
        ".social-share", ".share-buttons",
        ".related-posts", ".related-articles",
        ".comments", "#comments",
        ".cookie-banner", ".popup",
        "iframe",
    ],
    title_xpath=[
        "//h1",
        "//meta[@property='og:title']/@content",
    ],
    content_xpath=[
        "//article",
        "//main",
        "//*[@role='main']",
        "//div[contains(@class, 'content')]",
        "//div[contains(@class, 'article')]",
    ],
)


# ---------------------------------------------------------------------------
# Rule lookup
# ---------------------------------------------------------------------------

def _build_domain_index() -> Dict[str, SiteRule]:
    """Build a fast domain → rule lookup dictionary."""
    index: Dict[str, SiteRule] = {}
    for rule in SITE_RULES:
        for domain in rule.domains:
            # Normalise: strip leading dots and lower-case
            index[domain.lower().strip(".")] = rule
    return index


_DOMAIN_INDEX = _build_domain_index()


def get_rule_for_url(url: str) -> SiteRule:
    """
    Return the best matching SiteRule for *url*.

    Falls back to `FALLBACK_RULE` when no site-specific rule matches.
    """
    try:
        netloc = urlparse(url).netloc.lower()
    except Exception:
        logger.warning(f"Could not parse URL: {url}, using fallback rule")
        return FALLBACK_RULE

    # Remove port number if present
    if ":" in netloc:
        netloc = netloc.split(":")[0]

    # Try exact match first  (e.g. "edition.cnn.com")
    if netloc in _DOMAIN_INDEX:
        logger.debug(f"Exact domain match: {netloc}")
        return _DOMAIN_INDEX[netloc]

    # Strip www. and try again
    bare = netloc.removeprefix("www.")
    if bare in _DOMAIN_INDEX:
        logger.debug(f"Bare domain match: {bare}")
        return _DOMAIN_INDEX[bare]

    # Try parent domain (e.g. "sports.bbc.co.uk" → "bbc.co.uk")
    parts = bare.split(".")
    for i in range(1, len(parts)):
        parent = ".".join(parts[i:])
        if parent in _DOMAIN_INDEX:
            logger.debug(f"Parent domain match: {parent}")
            return _DOMAIN_INDEX[parent]

    logger.debug(f"No specific rule for {netloc}, using fallback")
    return FALLBACK_RULE
