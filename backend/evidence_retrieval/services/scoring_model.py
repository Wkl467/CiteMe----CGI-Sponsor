# Scoring model service - credibility score calculation logic
# This module implements algorithms for calculating credibility scores based on sources

from typing import List, Dict
import re

def calculate_source_quality(source: Dict) -> float:
    """
    Calculate quality score for a single source
    Factors include domain authority, recency, and content quality
    """
    score = 0.5  # Base score
    
    # Domain authority check (simplified)
    url = source.get("url", "").lower()
    trusted_domains = [".edu", ".gov", ".org", "wikipedia", "scholar"]
    if any(domain in url for domain in trusted_domains):
        score += 0.2
    
    # Snippet quality (length and content)
    snippet = source.get("snippet", "")
    if len(snippet) > 100:
        score += 0.1
    
    # Check for academic indicators
    academic_keywords = ["research", "study", "journal", "peer-reviewed", "published"]
    if any(keyword in snippet.lower() for keyword in academic_keywords):
        score += 0.2
    
    return min(score, 1.0)

def calculate_claim_source_match(claim: str, source: Dict) -> float:
    """
    Calculate how well a source matches a claim
    Uses keyword overlap and semantic similarity (simplified)
    """
    claim_words = set(re.findall(r'\b\w+\b', claim.lower()))
    source_text = (source.get("title", "") + " " + source.get("snippet", "")).lower()
    source_words = set(re.findall(r'\b\w+\b', source_text))
    
    if not claim_words:
        return 0.0
    
    overlap = len(claim_words & source_words) / len(claim_words)
    return min(overlap, 1.0)

def calculate_credibility_score(claim: str, sources: List[Dict]) -> Dict:
    """
    Calculate overall credibility score for a claim based on multiple sources
    Returns score (0-1), confidence level, and explanation
    """
    if not sources:
        return {
            "score": 0.0,
            "confidence": 0.0,
            "explanation": "No sources found to verify this claim."
        }
    
    total_score = 0.0
    total_weight = 0.0
    
    for source in sources:
        quality = calculate_source_quality(source)
        match = calculate_claim_source_match(claim, source)
        weight = quality * match
        
        total_score += weight
        total_weight += weight
    
    if total_weight == 0:
        final_score = 0.0
        confidence = 0.0
    else:
        final_score = total_score / total_weight
        confidence = min(len(sources) / 10.0, 1.0)  # More sources = higher confidence
    
    # Generate explanation
    explanation = f"Based on {len(sources)} source(s), "
    if final_score >= 0.7:
        explanation += "the claim appears highly credible."
    elif final_score >= 0.4:
        explanation += "the claim has moderate credibility."
    else:
        explanation += "the claim has low credibility or lacks sufficient evidence."
    
    return {
        "score": round(final_score, 3),
        "confidence": round(confidence, 3),
        "explanation": explanation
    }


