import importlib.util
import sys
import types
from pathlib import Path


def load_module_from_path(path: str, mod_name: str) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(mod_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = module
    spec.loader.exec_module(module)  # type: ignore
    return module


def test_scoring_best_evidence_and_score():
    pkg_dir = Path(__file__).resolve().parent
    scoring_path = str((pkg_dir / ".." / "scoring.py").resolve())
    scoring = load_module_from_path(scoring_path, "evidence_scoring_test_module")

    # monkeypatch the model.predict to deterministic logits
    class DummyModel:
        def predict(self, pairs):
            # two pairs -> two logits sets: first favors entailment, second favors contradiction
            return [[-1.0, 3.0, 0.0], [2.0, -1.0, 0.0]]

    scoring.model = DummyModel()

    claim = "Earth is round"
    refs = [
        {"snippet": "Scientists have shown the Earth is round."},
        {"snippet": "Some ancient beliefs said the Earth was flat."},
    ]

    result = scoring.calculate_truth_score(claim, refs)

    assert isinstance(result, dict)
    assert result["verdict"] == "True"
    # truth_score rounded to 2 decimals for the high entailment logits above will be near 0.94
    assert result["truth_score"] >= 0.9
    assert result["best_evidence"] == refs[0]["snippet"]


def test_retrieve_references_mapping(monkeypatch):
    pkg_dir = Path(__file__).resolve().parent
    retrieval_path = str((pkg_dir / ".." / "retrieval.py").resolve())
    retrieval = load_module_from_path(retrieval_path, "evidence_retrieval_test_module")

    # stub semantic_search so we don't download or encode models
    async def fake_semantic_search(query: str, k: int = 3):
        return [
            {"title": "fact", "url": "test://1", "snippet": f"found for {query}"}
        ]

    monkeypatch.setattr(retrieval, "semantic_search", fake_semantic_search)

    claims = ["Claim A", "Claim B"]
    results = retrieval.retrieve_references_sync(claims)

    assert isinstance(results, dict)
    assert "Claim A" in results and "Claim B" in results
    assert len(results["Claim A"]) == 1
    assert results["Claim A"][0]["snippet"] == "found for Claim A"
