import asyncio
from typing import List, Dict, TypedDict
from tavily import TavilyClient
import os

# Initialize Tavily client with API key from environment
api_key = os.getenv("TAVILY_API_KEY", "")
client = TavilyClient(api_key=api_key)

class Reference(TypedDict):
    title: str
    url: str
    snippet: str

# Retrieval Function using Tavily API
async def retrieve_references(claims: List[str]) -> Dict[str, List[Reference]]:
    """
    Retrieve evidence for claims using Tavily Search API.
    Returns a dictionary mapping each claim to a list of reference snippets.
    """
    all_references: Dict[str, List[Reference]] = {}
    max_results = 5
    
    for claim in claims:
        try:
            # Search for evidence using Tavily with advanced search
            response = client.search(
                query=claim,
                max_results=max_results,
                search_depth="advanced",  # Use advanced search for comprehensive results
                include_raw_content=False # Don't need full HTML
            )
            
            references: List[Reference] = []
            
            for result in response.get("results", []):
                content = result.get("content", "")
                # Take first 600 characters for richer context
                if len(content) > 600:
                    content = content[:600]
                    last_period = content.rfind(".")
                    if last_period > 300:
                        content = content[:last_period + 1]
                
                references.append({
                    "title": result.get("title", "Source"),
                    "url": result.get("url", ""),
                    "snippet": content,
                })
            
            all_references[claim] = references
            
        except Exception as e:
            # Return error information if search fails
            all_references[claim] = [
                {
                    "title": "tavily_error",
                    "url": "tavily://error",
                    "snippet": f"Error retrieving evidence: {str(e)}",
                }
            ]
    
    return all_references

# Synchronous helper wrapper for convenience in scripts/tests
def retrieve_references_sync(claims: List[str]) -> Dict[str, List[Reference]]:
    return asyncio.run(retrieve_references(claims))


