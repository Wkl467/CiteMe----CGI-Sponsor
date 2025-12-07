from typing import Dict, List
import numpy as np
import torch
from sentence_transformers import CrossEncoder

"""
Calculates truth scores for claims using NLI (Natural Language Inference).
Uses an ensemble voting approach across all evidence.
"""

MODEL_NAME = 'cross-encoder/nli-distilroberta-base'

model = CrossEncoder(MODEL_NAME)


def calculate_truth_score(claim: str, references: List[Dict[str, str]]) -> Dict[str, any]:
    if not references:
        return {
            "truth_score": 0.0,
            "verdict": "No Evidence",
            "best_evidence": "No references found",
            "details": []
        }

    pairs = [(claim, ref['snippet']) for ref in references]
    scores = model.predict(pairs)

    # Apply softmax to all scores at once
    probs = torch.nn.functional.softmax(torch.tensor(scores), dim=1)

    # Collect all evidence scores
    all_entailment = []
    all_contradiction = []
    details = []

    for i in range(len(references)):
        contradiction_score = probs[i][0].item()
        entailment_score = probs[i][1].item()
        neutral_score = probs[i][2].item()

        snippet = references[i]['snippet']
        
        # Only consider evidence with meaningful stance (not pure neutral)
        total_stance = entailment_score + contradiction_score
        
        if total_stance >= 0.05:  # Has some stance
            all_entailment.append(entailment_score)
            all_contradiction.append(contradiction_score)
        
        details.append({
            "snippet": snippet,
            "entailment": round(entailment_score, 3),
            "contradiction": round(contradiction_score, 3),
            "neutral": round(neutral_score, 3)
        })
    
    # Aggregate across all evidence using weighted voting
    if len(all_entailment) == 0:
        # No evidence with meaningful stance
        return {
            "truth_score": 0.50,
            "verdict": "Uncertain",
            "best_evidence": references[0]['snippet'],
            "details": details
        }
    
    # Calculate aggregate scores
    avg_entailment = np.mean(all_entailment)
    avg_contradiction = np.mean(all_contradiction)
    max_entailment = np.max(all_entailment)
    max_contradiction = np.max(all_contradiction)
    
    # Weighted combination: 70% average + 30% max (to give weight to strong evidence)
    final_entailment = 0.7 * avg_entailment + 0.3 * max_entailment
    final_contradiction = 0.7 * avg_contradiction + 0.3 * max_contradiction
    
    # Determine verdict and score
    total = final_entailment + final_contradiction
    
    if total < 0.1:
        verdict = "Uncertain"
        truth_score = 0.5
    elif final_entailment > final_contradiction:
        verdict = "True"
        # Score represents confidence in truthfulness (0.5 to 1.0)
        confidence = final_entailment / total
        truth_score = 0.5 + (confidence - 0.5) * 1.0  # Scale to 0.5-1.0
    else:
        verdict = "False"
        # Score represents confidence in falsehood (0.0 to 0.5)
        confidence = final_contradiction / total
        truth_score = 0.5 - (confidence - 0.5) * 1.0  # Scale to 0.0-0.5
    
    # Find the best supporting evidence
    best_idx = 0
    if verdict == "True":
        best_idx = int(np.argmax([probs[i][1].item() for i in range(len(references))]))
    elif verdict == "False":
        best_idx = int(np.argmax([probs[i][0].item() for i in range(len(references))]))
    
    return {
        "truth_score": round(max(0.0, min(1.0, truth_score)), 2),  # Clamp to [0,1]
        "verdict": verdict,
        "best_evidence": references[best_idx]['snippet'],
        "details": details
    }
