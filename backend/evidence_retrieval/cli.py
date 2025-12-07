import argparse
import os
from typing import List, Dict
import asyncio
import llm_scoring

import scoring
import retrieval


def run_once(claim: str, top_k: int, sample_size: int, verbose: bool = False) -> None:
    # Use Tavily for retrieval
    results_map = retrieval.retrieve_references_sync([claim], settings={"top_k": top_k})
    refs: List[Dict[str, str]] = results_map.get(claim, [])

    score = scoring.calculate_truth_score(claim, refs)

    if verbose:
        print("\n=== DEBUG: Scoring Details ===")
        for i, detail in enumerate(score.get("details", []), 1):
            # Check if it's NLI scoring (has entailment) or LLM scoring (has llm_response)
            if 'entailment' in detail:
                print(f"Evidence {i}:")
                print(f"  Entailment: {detail['entailment']:.3f}, Contradiction: {detail['contradiction']:.3f}, Neutral: {detail['neutral']:.3f}")
                # Check if old-style details with candidate_score exist
                if 'candidate_score' in detail:
                    print(f"  -> Candidate Score: {detail['candidate_score']}, Verdict: {detail['candidate_verdict']}, Certainty: {detail['certainty']}")
            elif 'llm_response' in detail:
                print(f"LLM Response:\n{detail['llm_response']}")
                print(f"  -> Verdict: {detail['verdict']}, Confidence: {detail['confidence']}")
        print()

    print("\n=== Claim ===")
    print(claim)
    print("\n=== Verdict ===")
    print(f"Truth Score: {score.get('truth_score')}")
    print(f"Verdict:     {score.get('verdict')}")
    print("\n=== Best Evidence ===")
    print(score.get("best_evidence") or "(none)")

    if refs:
        print("\n=== Top References ===")
        for i, r in enumerate(refs, start=1):
            title = r.get("title") or "reference"
            url = r.get("url") or ""
            snippet = r.get("snippet") or ""
            print(f"[{i}] {title} {url}")
            print(snippet)
            print()


def main():
    parser = argparse.ArgumentParser(description="Run evidence retrieval + scoring for a claim")
    parser.add_argument("claim", nargs="?", help="Claim text to evaluate. If omitted, reads from --file.")
    parser.add_argument("--file", dest="file", help="Path to a text file containing the claim.")
    parser.add_argument("--top-k", dest="top_k", type=int, default=int(os.environ.get("TOP_K", 3)), help="Number of references to retrieve (default: 3)")
    parser.add_argument("--sample-size", dest="sample_size", type=int, default=int(os.environ.get("SAMPLE_SIZE", 200)), help="Number of dataset examples to index (default: 200)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show detailed scoring breakdown")

    args = parser.parse_args()

    claim_text = args.claim
    if claim_text is None and args.file:
        with open(args.file, "r", encoding="utf-8") as fh:
            claim_text = fh.read().strip()

    if not claim_text:
        parser.error("Please provide a claim argument or a --file pointing to a claim text.")

    run_once(claim_text, top_k=args.top_k, sample_size=args.sample_size, verbose=args.verbose)


if __name__ == "__main__":
    main()


