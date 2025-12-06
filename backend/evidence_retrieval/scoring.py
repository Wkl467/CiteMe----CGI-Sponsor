from sentence_transformers import CrossEncoder
import torch
from typing import List, Dict, Tuple, Any

# Model options:
# - "cross-encoder/nli-distilroberta-base": NLI model for entailment detection
MODEL_NAME = "cross-encoder/nli-distilroberta-base"
model = None


def _get_model():
    global model
    if model is None:
        model = CrossEncoder(MODEL_NAME)
    return model


def _preprocess_snippet(snippet: str, max_length: int = 200) -> str:
    """
    Preprocess snippets for NLI model to improve accuracy.
    NLI models work best with short, clean sentences.
    Extract the most relevant sentence if possible.
    """
    # Remove common formatting artifacts
    snippet = snippet.replace("[...]", "")
    snippet = snippet.replace("Image ", "")
    
    # Remove extra whitespace
    snippet = " ".join(snippet.split())
    
    # Try to extract first complete sentence (often the most relevant)
    sentences = snippet.split(". ")
    if sentences:
        # Use first sentence if it's substantial
        first_sentence = sentences[0].strip()
        if len(first_sentence) > 20:
            return first_sentence + ("." if not first_sentence.endswith(".") else "")
    
    # Fallback: Truncate to reasonable length
    if len(snippet) > max_length:
        snippet = snippet[:max_length]
        last_period = snippet.rfind(".")
        if last_period > max_length // 2:
            snippet = snippet[:last_period + 1]
    
    return snippet.strip()


def calculate_truth_score(claim: str, references: List[Dict[str, str]]) -> Dict[str, Any]:
    # Given a claim and a list of reference snippets, return a credibility score and the best evidence.

    if not references:
        return {
            "truth_score": 0.0,
            "verdict": "No Evidence",
            "best_evidence": None,
            "details": []
        }

    # Preprocess snippets for better NLI performance
    pairs = [(claim, _preprocess_snippet(ref["snippet"])) for ref in references]
    model = _get_model()
    scores = model.predict(pairs)

    best_score: float = -1.0
    best_verdict: str = "Unverified"
    best_snippet: str = ""
    highest_certainty: float = -1.0

    details = []

    # convert logits to probabilities using torch for numerical stability
    probs = torch.nn.functional.softmax(torch.tensor(scores), dim=1)

    for i in range(len(references)):
        contradiction_score = probs[i][0].item()
        entailment_score = probs[i][1].item()
        neutral_score = probs[i][2].item()

        # Compute candidate score and verdict
        # Strategy: Compare ONLY entailment vs contradiction, ignore neutral
        # Neutral just means "not a direct paraphrase" but evidence can still support/contradict
        
        # Calculate the truth score based on entailment vs contradiction ratio
        total_stance = entailment_score + contradiction_score
        
        if total_stance < 0.05:
            # Both entailment and contradiction are near zero - truly uncertain
            candidate_score = 0.5
            candidate_verdict = "Uncertain"
            certainty = neutral_score
        elif entailment_score > contradiction_score:
            # Evidence supports the claim
            # Score represents how much more it supports vs contradicts
            candidate_score = entailment_score / total_stance if total_stance > 0 else 0.5
            candidate_verdict = "True"
            certainty = entailment_score
        else:
            # Evidence contradicts the claim
            # Score represents how much it contradicts (high contradiction = high score for "False")
            candidate_score = contradiction_score / total_stance if total_stance > 0 else 0.5
            candidate_verdict = "False"
            certainty = contradiction_score

        details.append({
            "snippet": references[i]["snippet"],
            "entailment": entailment_score,
            "contradiction": contradiction_score,
            "neutral": neutral_score,
            "candidate_score": round(candidate_score, 3),
            "candidate_verdict": candidate_verdict,
            "certainty": round(certainty, 3)
        })

        # Select the best evidence: prioritize non-uncertain verdicts
        # Strategy: Pick the strongest True/False evidence, ignore Uncertain unless that's all we have
        if candidate_verdict != "Uncertain":
            # For True/False verdicts, pick the one with highest certainty
            if certainty > highest_certainty or best_verdict == "Unverified" or best_verdict == "Uncertain":
                highest_certainty = certainty
                best_score = candidate_score
                best_verdict = candidate_verdict
                best_snippet = references[i]["snippet"]
        elif best_verdict == "Unverified":
            # Only use Uncertain evidence if we haven't found ANYTHING yet
            highest_certainty = certainty
            best_score = candidate_score
            best_verdict = candidate_verdict
            best_snippet = references[i]["snippet"]

    return {
        "truth_score": round(float(best_score), 2),
        "verdict": best_verdict,
        "best_evidence": best_snippet,
        "details": details
    }