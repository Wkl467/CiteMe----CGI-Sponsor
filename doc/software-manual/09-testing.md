# 9. Testing Strategy

## 9.1 Testing Framework

| Layer | Framework | Runner Command |
|---|---|---|
| Backend (unit tests) | **pytest** (9.0.2) | `pytest` |
| Backend (async tests) | **pytest-asyncio** (1.3.0) | `pytest` (with the `asyncio` marker / mode) |
| Backend (API tests) | **FastAPI TestClient** (Starlette) | `pytest` |
| Frontend | — | No automated frontend test suite at present; manual QA covers the UI |

## 9.2 Test Organisation

Backend tests are co-located with their corresponding service modules. Two test files cover the entire backend:

```text
backend/
└── services/
    ├── Evidence_Retrieval/
    │   └── test_all.py        # Retrieval + scoring + main API + CLI + integration
    └── Web_Scraper/
        └── test_scraper.py    # Site rules + parser + anti-crawl + URL validation
```

> The Information Extraction service does not currently ship its own unit tests; behaviour for that layer is exercised end-to-end through `TestMain` / `TestIntegration` in `Evidence_Retrieval/test_all.py`, which spins the FastAPI app with a mocked NLP pipeline. Adding dedicated tests for `claim_detection`, `entity_extraction`, `keyword_extraction`, and `nlp_api` is a natural next step for new contributors.

## 9.3 Testing Approach

### 9.3.1 Unit Testing with Mocking

All tests isolate the component under test by mocking external dependencies. This is critical because:

- NLP models are large (several GB) and slow to load.
- External APIs (Tavily, Groq) require network access and API keys.
- Web scraping depends on live websites.

**Mocking approach**: tests use `unittest.mock.patch` (and `pytest`'s monkeypatch where convenient) to replace:

- The Tavily client (`retrieval.client`) with a `MagicMock` returning controlled JSON.
- The Groq call (`scoring.groq_analyze`) with a function that returns a parser-friendly `VERDICT/TRUTH_SCORE/REASONING` block.
- HTTP responses for the web scraper with controlled HTML strings.

### 9.3.2 Test Categories

| Category | Description | Example |
|---|---|---|
| Component initialisation | Verify dependencies are wired correctly | `test_scraper.py::TestSiteRules::test_wikipedia` |
| Core logic | Verify algorithm correctness with controlled inputs | `test_all.py::TestRetrieval::test_retrieve_references_success` |
| Edge cases | Verify boundary conditions and error handling | `test_all.py::TestScoring::test_check_claim_bounds_truth_score` |
| Integration | Verify multi-component interactions | `test_all.py::TestIntegration::test_full_pipeline` |
| API endpoints | Verify HTTP endpoint behaviour | `test_all.py::TestMain::test_root_endpoint` |
| URL validation | Verify scraper input parsing | `test_scraper.py::TestURLValidation::test_invalid_url_raises` |

## 9.4 Test Descriptions by Module

### 9.4.1 Evidence Retrieval, Scoring, API, CLI, and Integration

`backend/services/Evidence_Retrieval/test_all.py` exposes five test classes.

**`TestRetrieval`** — exercises `retrieval.retrieve_references` against a mocked Tavily client.

- `test_retrieve_references_success` — happy path with a mocked search response.
- `test_retrieve_references_error_handling` — Tavily raising propagates as a `tavily_error` reference rather than an exception.
- `test_retrieve_references_truncates_long_content` — long snippets are truncated at the last `.` past the 300-char mark, capped at 600 chars.
- `test_retrieve_references_multiple_claims` — many claims produce one entry per claim in the output dict.

**`TestScoring`** — exercises `scoring.check_claim` against a mocked Groq call.

- `test_check_claim_with_evidence` — full happy path through the LLM and post-processing.
- `test_check_claim_no_evidence` — empty references short-circuit with verdict `"No Evidence"`.
- `test_check_claim_false_verdict` — parses a `False` LLM verdict.
- `test_check_claim_uncertain_verdict` — parses an `Uncertain` LLM verdict.
- `test_check_claim_bounds_truth_score` — final score is clamped to `[0.0, 1.0]` even if the LLM returns out-of-range values.
- `test_check_claim_llm_error_handling` — LLM raising returns a `verdict="Error"` record instead of crashing the request.
- `test_check_claim_limits_evidence_count` — at most five evidence items reach the LLM prompt.

**`TestMain`** — uses FastAPI's `TestClient` to hit the live API surface with mocked services.

- `test_root_endpoint` — `GET /` returns the status payload.
- `test_retrieve_references_endpoint` — `POST /retrieve-references` orchestrates retrieval and scoring with both mocked.
- `test_retrieve_references_multiple_claims` — multi-claim payload preserves order.

**`TestCLI`** — exercises `Evidence_Retrieval/cli.py`.

- `test_run_once_displays_results` — successful CLI run prints scored output.
- `test_run_once_handles_no_references` — an empty retrieval result does not raise.

**`TestIntegration`** — `test_full_pipeline` mocks Tavily and Groq simultaneously and asserts a complete request returns scored references.

### 9.4.2 Web Scraper

`backend/services/Web_Scraper/test_scraper.py` exposes four test classes.

**`TestSiteRules`** (9 tests) — domain-to-rule matching for Wikipedia, BBC (and `bbc.co.uk` subdomain), CNN, Guardian, Medium, Stack Overflow, GitHub, ArXiv-style URLs, plus an unknown-domain fallback case and a no-scheme URL handling case.

**`TestParser`** (4 tests) — fallback-rule article extraction, empty-HTML handling, navigation/footer removal, and Wikipedia-specific selector extraction.

**`TestAntiCrawl`** (3 tests) — the User-Agent pool returns non-empty strings, default headers contain the essential keys, and a custom UA can be injected.

**`TestURLValidation`** (4 tests) — well-formed URLs are accepted, scheme-less URLs are upgraded to HTTPS, malformed URLs raise `ValueError`, and surrounding whitespace is stripped before validation.

## 9.5 Running Tests

### 9.5.1 All Backend Tests

```bash
# From the project root directory
cd backend
pytest -v
```

### 9.5.2 Specific Test Modules

```bash
# Evidence Retrieval, scoring, API, CLI, and integration
pytest services/Evidence_Retrieval/test_all.py -v

# Web Scraper
pytest services/Web_Scraper/test_scraper.py -v
```

### 9.5.3 Test Coverage

```bash
# Run with coverage report
pytest --cov=services --cov-report=term-missing -v
```

## 9.6 Mocking Example

A representative example of the mocking pattern used in `test_all.py`:

```python
@patch("services.Evidence_Retrieval.scoring.groq_analyze")
def test_check_claim_with_evidence(mock_groq):
    mock_groq.return_value = (
        "VERDICT: True\n"
        "TRUTH_SCORE: 0.92\n"
        "REASONING: Multiple high-quality sources agree."
    )
    references = [
        {"title": "Reuters", "url": "https://reuters.com/x", "snippet": "...",
         "weight": 0.95, "domain_score": 0.95, "semantic_score": 0.9},
    ]
    result = check_claim("The Earth orbits the Sun.", references)

    assert result["verdict"] == "True"
    assert 0.0 <= result["truth_score"] <= 1.0
```

This approach ensures tests are:

- **Fast** — no model loading or network access required.
- **Deterministic** — no dependency on external services or live web pages.
- **Isolated** — each test controls its own inputs and expected outputs.

## 9.7 Manual QA for the Frontend and Share Flow

Until automated frontend tests exist, the following scenarios should be exercised manually before merging changes that touch the frontend or share API.

1. Submit free-form text on the home page and confirm a results page renders with claim highlights.
2. Submit a URL through the home page (or `POST /crawler` directly) and verify the extracted text feeds the same results page.
3. Click **Share** on a results page, copy the URL, and open it in a private/incognito window — the result should render as the visitor.
4. Enable password protection on a shared result, then verify that:
   - The owner sees the result without prompting (matched by `owner_uid`).
   - A visitor without the password is prompted.
   - The wrong password returns 401 and the right password returns 200.
5. Disable password protection and confirm the share becomes publicly viewable.
