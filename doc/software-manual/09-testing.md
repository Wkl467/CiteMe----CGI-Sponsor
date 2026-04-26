# 9. Testing Strategy

## 9.1 Testing Framework

| Layer | Framework | Runner Command |
|---|---|---|
| Backend (unit tests) | **pytest** (9.0.2) | `pytest` |
| Backend (async tests) | **pytest-asyncio** (1.3.0) | `pytest` (with async marker) |
| Backend (API tests) | **FastAPI TestClient** | `pytest` |
| Frontend | — | (No automated frontend tests at present) |

## 9.2 Test Organisation

Tests are co-located with their corresponding service modules:

```
backend/
├── services/
│   ├── Information_Extraction/
│   │   └── tests/
│   │       ├── test_api_init.py           # API package exports
│   │       ├── test_claim_detection.py    # ClaimDetector unit tests
│   │       ├── test_entity_extraction.py  # EntityExtractor unit tests
│   │       ├── test_keyword_extraction.py # KeywordExtractor unit tests
│   │       ├── test_nlp_api.py            # NLP API integration tests
│   │       └── test_nlp_pipeline.py       # NLPPipeline unit tests
│   ├── Evidence_Retrieval/
│   │   └── test_all.py                    # Retrieval + scoring + API tests
│   └── Web_Scraper/
│       └── test_scraper.py                # Scraper unit tests
```

## 9.3 Testing Approach

### 9.3.1 Unit Testing with Mocking

All tests isolate the component under test by mocking external dependencies. This is critical because:
- NLP models are large (several GB) and slow to load
- External APIs (Tavily, Groq) require network access and API keys
- Web scraping depends on live websites

**Mocking approach**: The tests use `pytest`'s `monkeypatch` fixture and `unittest.mock.patch` to replace:
- NLP model objects (spaCy, Transformers, KeyBERT) with fake classes
- External API clients (Tavily, Groq) with mock return values
- HTTP responses with controlled test data

### 9.3.2 Test Categories

| Category | Description | Example Files |
|---|---|---|
| **Component Initialisation** | Verify models are loaded with correct parameters | `test_claim_detection.py::test_claim_detector_init_loads_pipeline` |
| **Core Logic** | Verify algorithm correctness with controlled inputs | `test_claim_detection.py::test_is_claim_applies_opinion_penalty` |
| **Edge Cases** | Verify boundary conditions and error handling | `test_all.py::test_check_claim_bounds_truth_score` |
| **Integration** | Verify multi-component interactions | `test_nlp_api.py::test_analyze_text_end_to_end` |
| **API Endpoints** | Verify HTTP endpoint behaviour | `test_all.py::TestMain::test_root_endpoint` |

## 9.4 Test Descriptions by Module

### 9.4.1 Information Extraction Tests

**`test_claim_detection.py`** (4 tests):
- `test_claim_detector_init_loads_pipeline` — Verifies that the ClaimDetector initialises the BART-MNLI zero-shot classification pipeline.
- `test_is_claim_returns_true_for_factual_sentence` — Verifies factual sentences score above threshold.
- `test_is_claim_applies_opinion_penalty` — Verifies that opinion cues ("I think") trigger the 0.4× penalty multiplier.
- `test_penalize_opinion_with_question_mark` — Verifies the question mark 0.6× penalty.

**`test_entity_extraction.py`** (2 tests):
- `test_entity_extractor_init_loads_spacy_model` — Verifies `en_core_web_trf` model loading.
- `test_extract_returns_text_label_pairs` — Verifies entity extraction returns `(text, label)` tuples.

**`test_keyword_extraction.py`** (2 tests):
- `test_keyword_extractor_init_loads_keybert` — Verifies KeyBERT model instantiation.
- `test_extract_keywords_returns_keyword_strings` — Verifies keyword strings are returned without scores.

**`test_nlp_pipeline.py`** (2 tests):
- `test_nlp_pipeline_initialization` — Verifies all dependencies are wired correctly.
- `test_process_text_returns_structured_claims` — Verifies the aggregated output structure.

**`test_nlp_api.py`** (multiple tests):
- Clause splitting tests (no conjunction, with conjunction, short parts merging)
- Singleton pattern initialisation test
- Input validation tests (None, empty, whitespace)
- End-to-end text analysis tests

**`test_api_init.py`** (2 tests):
- `test_api_all_exports_expected_symbols` — Verifies `__all__` exports.
- `test_api_exported_symbols_are_callable` — Verifies exported functions are callable.

### 9.4.2 Evidence Retrieval & Scoring Tests

**`test_all.py`** includes four test classes:

**`TestRetrieval`** (4 tests):
- Successful retrieval with mocked Tavily API
- Error handling when API fails
- Long content truncation behaviour
- Multiple claims retrieval

**`TestScoring`** (6 tests):
- Claim checking with valid evidence
- No-evidence handling
- False verdict processing
- Uncertain verdict processing
- Truth score bounds enforcement (clamped to [0.0, 1.0])
- LLM error handling
- Evidence count limiting (max 5)

**`TestMain`** (3 tests):
- Root endpoint status check
- `/retrieve-references` endpoint with mocked pipeline
- Multiple claims endpoint processing

**`TestCLI`** (1 test):
- CLI `run_once()` display verification

### 9.4.3 Web Scraper Tests

**`test_scraper.py`** includes three test classes:

**`TestSiteRules`** (9 tests):
- Domain-to-rule matching for Wikipedia, BBC, CNN, Guardian, Medium, Stack Overflow, GitHub, ArXiv
- Unknown domain fallback behaviour

**`TestParser`** (4+ tests):
- Fallback rule article extraction
- Empty HTML handling
- Navigation/footer removal
- Wikipedia-specific rule extraction

**`TestAntiCrawl`** (header/user-agent tests):
- User-Agent pool selection
- Header construction

## 9.5 Running Tests

### 9.5.1 All Backend Tests

```bash
# From the project root directory
cd backend
pytest -v
```

### 9.5.2 Specific Test Modules

```bash
# Information Extraction tests
pytest services/Information_Extraction/tests/ -v

# Evidence Retrieval tests
pytest services/Evidence_Retrieval/test_all.py -v

# Web Scraper tests
pytest services/Web_Scraper/test_scraper.py -v
```

### 9.5.3 Test Coverage

```bash
# Run with coverage report
pytest --cov=services --cov-report=term-missing -v
```

## 9.6 Mocking Example

Below is a representative example of the mocking strategy used across the test suite:

```python
# Example: Testing ClaimDetector with a fake Transformers pipeline
def test_is_claim_returns_true_for_factual_sentence(monkeypatch):
    def fake_pipeline(task, model):
        def fake_classifier(sentence, candidate_labels):
            return {
                "labels": ["factual claim", "opinion/comment"],
                "scores": [0.88, 0.12],
            }
        return fake_classifier

    monkeypatch.setattr(claim_module, "pipeline", fake_pipeline)
    detector = claim_module.ClaimDetector()

    is_claim, score = detector.is_claim("The Earth revolves around the Sun.")

    assert is_claim is True
    assert score == 0.88
```

This approach ensures tests are:
- **Fast** — No model loading required
- **Deterministic** — No dependency on external services or network
- **Isolated** — Each test controls its own inputs and expected outputs
