# Web Scraper Service Package
# Provides URL content fetching and extraction capabilities.
#
# Usage:
#   from services.Web_Scraper import scrape_url
#   result = await scrape_url("https://example.com/article")

from .scraper import scrape_url, scrape_url_sync

__all__ = ["scrape_url", "scrape_url_sync"]
