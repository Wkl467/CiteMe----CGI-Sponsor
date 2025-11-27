from sentence_transformers import CrossEncoder
import torch
from typing import List, Dict, Tuple

MODEL_NAME = 'cros-encoder/nli-distilroberta-base'
model = CrossEncoder(MODEL_NAME)

def calculate_truth_score(claim: str, references: List[Dict[str, str]]) -> Dict[str, any]:
    if not references:
        return {
            "truth score": 0.0,
            "verdict": "No Evidence",
            "evidence": "No references found"
        }
    
    pairs = [(claim, ref['snippet']) for ref in references]
    scores = model.predict(pairs)
    best_score = -1
    best_verdict = "Unverified"
    best_snippet = "No evidence found"
    highest_certainty = 0.0

    for i, score_set in enumerate(scores):
        probs = torch.nn.functional.softmax(torch.tensor(score_set, dim=0))

        contradiction_score = probs[0].item()
        entailment_score = probs[1].item()
        neutral_score = probs[2].item()

        snippet = references[i]['snippet']

        if entailment_score > 0.5 and entailment_score > highest_certainty:
            highest_certainty = entailment_score
            best_score = entailment_score
            best_verdict = "True"
            best_snippet = snippet

        elif contradiction_score > 0.5 and contradiction_score > highest_certainty:
            highest_certainty = contradiction_score
            best_score = 1.0 - contradiction_score
            best_verdict = "False"
            best_snippet = snippet

        if best_score == -1:
            best_score = 0.5
            best_verdict = "Unverified"
        
        return {
            "truth_score": round(best_score, 2),
            "verdict": best_verdict,
            "best_evidence": best_snippet
        }