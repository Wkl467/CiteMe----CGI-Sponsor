"""Integration tests that load real models and dataset.

These tests require network access (to download models and the FEVER dataset)
and may take a few minutes on first run. Control runtime via env vars:

- SAMPLE_SIZE: number of FEVER claims to index (default: 50)
- TOP_K: number of references to retrieve per claim (default: 3)
- NETWORK_REQUIRED: set to 1 to enable tests, else they are skipped
"""

import os
from pathlib import Path
import importlib.util
import sys
import pytest


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore
    return module


SAMPLE_SIZE = int(os.environ.get("SAMPLE_SIZE", "50"))
TOP_K = int(os.environ.get("TOP_K", "3"))
NETWORK_REQUIRED = os.environ.get("NETWORK_REQUIRED", "0") == "1"


@pytest.fixture(scope="session")
def modules():
    tests_dir = Path(__file__).resolve().parent
    retrieval_path = (tests_dir / ".." / "retrieval.py").resolve()
    scoring_path = (tests_dir / ".." / "scoring.py").resolve()

    retrieval = load_module(retrieval_path, "integration_retrieval")
    scoring = load_module(scoring_path, "integration_scoring")
    return retrieval, scoring


@pytest.mark.skipif(not NETWORK_REQUIRED, reason="Network access required to download models/dataset")
def test_prepare_index_small_sample(modules):
    retrieval, _ = modules
    retrieval.ensure_indexed(dataset_size=SAMPLE_SIZE)


@pytest.mark.skipif(not NETWORK_REQUIRED, reason="Network access required to download models/dataset")
def test_retrieval_basic_flow(modules):
    retrieval, _ = modules
    retrieval.ensure_indexed(dataset_size=SAMPLE_SIZE)

    claims = [
        "The Earth revolves around the Sun",
        "The Moon is made of cheese",
    ]
    results = retrieval.retrieve_references_sync(claims, settings={"top_k": TOP_K})

    assert isinstance(results, dict)
    for c in claims:
        assert c in results
        assert isinstance(results[c], list)
        assert len(results[c]) <= TOP_K
        if results[c]:
            item = results[c][0]
            assert isinstance(item, dict)
            assert "snippet" in item


@pytest.mark.skipif(not NETWORK_REQUIRED, reason="Network access required to download models/dataset")
def test_scoring_output_structure(modules):
    retrieval, scoring = modules
    retrieval.ensure_indexed(dataset_size=SAMPLE_SIZE)

    claim = "The Earth revolves around the Sun"
    refs_map = retrieval.retrieve_references_sync([claim], settings={"top_k": TOP_K})
    refs_for_claim = refs_map.get(claim, [])

    score = scoring.calculate_truth_score(claim, refs_for_claim)

    assert isinstance(score, dict)
    assert "truth_score" in score
    assert "verdict" in score
    assert "best_evidence" in score


@pytest.mark.skipif(not NETWORK_REQUIRED, reason="Network access required to download models/dataset")
def test_retrieval_top_k_respected(modules):
    retrieval, _ = modules
    retrieval.ensure_indexed(dataset_size=SAMPLE_SIZE)

    claim = "Water boils at 100 degrees Celsius at sea level"
    for k in (1, 2, 5):
        refs = retrieval.retrieve_references_sync([claim], settings={"top_k": k}).get(claim, [])
        assert len(refs) <= k
"""Integration test which actually loads models and the FEVER dataset.

Note: This will download model weights and the FEVER dataset. Run only when you want
to perform a real integration check (network access required). The test keeps the
dataset size small by default to make runs faster; adjust SAMPLE_SIZE env var to change.
"""
import os
from pathlib import Path
import importlib.util
import sys


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore
    return module


SAMPLE_SIZE = int(os.environ.get("SAMPLE_SIZE", "200"))


def run_integration():
    tests_dir = Path(__file__).resolve().parent
    retrieval_path = (tests_dir / ".." / "retrieval.py").resolve()
    scoring_path = (tests_dir / ".." / "scoring.py").resolve()

    retrieval = load_module(retrieval_path, "integration_retrieval")
    scoring = load_module(scoring_path, "integration_scoring")

    print("Preparing retrieval index (this may download models and dataset)")
    # Force a smaller index to keep runtime reasonable for testing
    retrieval.ensure_indexed(dataset_size=SAMPLE_SIZE)

    # Pick a sample claim (you can change this at runtime)
    claim = "The Earth revolves around the Sun"

    # Find candidate references
    refs = retrieval.retrieve_references_sync([claim], settings={"top_k": 5})
    refs_for_claim = refs.get(claim, [])

    print(f"Retrieved {len(refs_for_claim)} references (showing up to 3):")
    for r in refs_for_claim[:3]:
        print(" -", r["snippet"][:200])

    print("Scoring claim against retrieved references (this may download the CrossEncoder)")
    score = scoring.calculate_truth_score(claim, refs_for_claim)

    print("Result:")
    print(score)

    # Basic assertions to make this usable as a test script
    assert isinstance(refs_for_claim, list)
    assert "truth_score" in score


if __name__ == "__main__":
    print("WARNING: This will download model weights and datasets. Proceeding...")
    run_integration()
