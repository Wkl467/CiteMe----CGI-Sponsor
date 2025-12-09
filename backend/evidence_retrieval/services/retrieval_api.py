# Retrieval API service - Google/Bing API integration
# This module handles API calls to external search engines for source retrieval

import requests
import os
from typing import List, Dict

# API keys should be stored in environment variables
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_SEARCH_ENGINE_ID = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
BING_API_KEY = os.getenv("BING_API_KEY")

def search_google(query: str, max_results: int = 10) -> List[Dict]:
    """
    Search Google Custom Search API for relevant sources
    Returns a list of search results with titles, URLs, and snippets
    """
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_API_KEY,
        "cx": GOOGLE_SEARCH_ENGINE_ID,
        "q": query,
        "num": min(max_results, 10)  # Google limits to 10 per request
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("items", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "snippet": item.get("snippet", ""),
                "source": "google"
            })
        return results
    except Exception as e:
        print(f"Google search error: {e}")
        return []

def search_bing(query: str, max_results: int = 10) -> List[Dict]:
    """
    Search Bing Search API for relevant sources
    Returns a list of search results with titles, URLs, and snippets
    """
    url = "https://api.bing.microsoft.com/v7.0/search"
    headers = {
        "Ocp-Apim-Subscription-Key": BING_API_KEY
    }
    params = {
        "q": query,
        "count": min(max_results, 50)  # Bing allows up to 50 per request
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("webPages", {}).get("value", []):
            results.append({
                "title": item.get("name", ""),
                "url": item.get("url", ""),
                "snippet": item.get("snippet", ""),
                "source": "bing"
            })
        return results
    except Exception as e:
        print(f"Bing search error: {e}")
        return []

def search_sources(query: str, max_results: int = 10) -> List[Dict]:
    """
    Search multiple sources (Google and Bing) and combine results
    Returns a deduplicated list of sources sorted by relevance
    """
    google_results = search_google(query, max_results // 2)
    bing_results = search_bing(query, max_results // 2)
    
    # Combine and deduplicate by URL
    all_results = google_results + bing_results
    seen_urls = set()
    unique_results = []
    
    for result in all_results:
        if result["url"] not in seen_urls:
            seen_urls.add(result["url"])
            unique_results.append(result)
    
    return unique_results[:max_results]


