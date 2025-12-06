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
async def retrieve_references(claims: List[str], settings: any = None) -> Dict[str, List[Reference]]:
    """
    Retrieve evidence for claims using Tavily Search API.
    Returns a dictionary mapping each claim to a list of reference snippets.
    """
    all_references: Dict[str, List[Reference]] = {}
    
    # Get number of results to retrieve (default 3)
    max_results = 3
    if settings and isinstance(settings, dict):
        max_results = settings.get("top_k", 3)
    
    for claim in claims:
        try:
            # Search for evidence using Tavily
            response = client.search(
                query=claim,
                max_results=max_results,
                search_depth="advanced",  # Use advanced search for better quality
                include_answer=True,      # Get AI-generated summary
                include_raw_content=False # Don't need full HTML
            )
            
            references: List[Reference] = []
            
            # Add the AI-generated answer as the first reference
            if response.get("answer"):
                references.append({
                    "title": "Tavily AI Summary",
                    "url": "tavily://summary",
                    "snippet": response["answer"]
                })
            
            # Add search results as additional references
            for result in response.get("results", []):
                # Limit snippet length for better NLI model performance
                content = result.get("content", "")
                # Take first 300 characters, try to end at sentence
                if len(content) > 300:
                    content = content[:300]
                    last_period = content.rfind(".")
                    if last_period > 150:
                        content = content[:last_period + 1]
                
                references.append({
                    "title": result.get("title", "Source"),
                    "url": result.get("url", ""),
                    "snippet": content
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
def retrieve_references_sync(claims: List[str], settings: any = None) -> Dict[str, List[Reference]]:
    return asyncio.run(retrieve_references(claims, settings))


