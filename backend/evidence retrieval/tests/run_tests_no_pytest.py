"""Fallback test runner for environments without pytest installed.

This script loads the test module and invokes the test functions directly. It
is meant for development environments where pytest is not available.
"""
from pathlib import Path
import importlib.util
import sys
import asyncio


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore
    return module


def run():
    tests_dir = Path(__file__).resolve().parent
    test_path = tests_dir / "test_retrieval_and_scoring.py"
    mod = load_module(test_path, "_evidence_tests_fallback")

    print("Running scoring test...")
    try:
        mod.test_scoring_best_evidence_and_score()
        print(" - scoring test passed")
    except AssertionError:
        print(" - scoring test FAILED")
        raise

    print("Running retrieval test...")
    try:
        # run the asyncio test helper via event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        # the test_retrieve_references_mapping expects a 'monkeypatch' fixture; instead, we call
        # the same logic directly here.
        pkg_dir = Path(__file__).resolve().parent
        retrieval_path = str((pkg_dir / ".." / "retrieval.py").resolve())
        retrieval = load_module(retrieval_path, "cite_me_retrieval_local")

        async def fake_semantic_search(query: str, k: int = 3):
            return [{"title": "fact", "url": "test://1", "snippet": f"found for {query}"}]

        retrieval.semantic_search = fake_semantic_search

        claims = ["Claim A", "Claim B"]
        results = retrieval.retrieve_references_sync(claims)

        assert isinstance(results, dict)
        assert "Claim A" in results and "Claim B" in results
        assert len(results["Claim A"]) == 1

        print(" - retrieval test passed")

    except Exception as e:
        print(" - retrieval test FAILED", e)
        raise


if __name__ == "__main__":
    run()
