# 8. Coding Conventions, Maintainability, and Design Patterns

This chapter documents the conventions and patterns developers should follow when extending the codebase. The goal is to keep the code readable, the architecture predictable, and the cost of change low.

## 8.1 General Conventions

### 8.1.1 Language Standards

| Layer | Language | Style Guide |
|---|---|---|
| Backend | Python 3.12 | PEP 8, type hints on public function signatures, `logging.getLogger(__name__)` for module loggers |
| Frontend | TypeScript (strict mode) | ESLint with the Next.js recommended config |
| Documentation | Markdown | CommonMark, with VitePress-flavoured extensions (admonitions where useful) |

### 8.1.2 File and Directory Naming

- **Python modules**: `snake_case.py` (e.g. `claim_detection.py`, `nlp_pipeline.py`).
- **Python packages**: `PascalCase` directories that mirror service names (e.g. `Information_Extraction/`, `Evidence_Retrieval/`, `Web_Scraper/`).
- **TypeScript components**: `kebab-case.tsx` (e.g. `graded-text.tsx`).
- **TypeScript utilities**: `camelCase.ts` (e.g. `grading-system.ts`).
- **Next.js routes**: follow App Router conventions (`page.tsx`, `layout.tsx`, `route.ts`, `[param]/`).
- **Test files**: prefixed with `test_` (Python) following pytest discovery conventions.

### 8.1.3 Import Organisation

Python imports follow the standard PEP 8 ordering:

1. Standard library imports
2. Third-party library imports
3. Local application imports

Within each group, imports are ordered alphabetically where practical. Optional imports (e.g. `groq`, `sentence_transformers`) are wrapped in `try/except` so the module can still load when an optional dependency is missing.

## 8.2 Design Patterns Used

### 8.2.1 Singleton Pattern

The NLP Pipeline in `nlp_api.py` uses the Singleton pattern to ensure that heavyweight ML models (spaCy, BART, KeyBERT) are loaded exactly once per process. This is implemented via module-level globals (`_nlp_pipeline`, `_pipeline_initialized`) and a lazy initialiser, which means tests can monkeypatch the module-level variables without re-loading any model.

```python
_nlp_pipeline = None
_pipeline_initialized = False

def _initialize_pipeline():
    global _nlp_pipeline, _pipeline_initialized
    if _pipeline_initialized:
        return _nlp_pipeline
    # ... load models ...
    _pipeline_initialized = True
    return _nlp_pipeline
```

### 8.2.2 Strategy Pattern

The Web Scraper uses the Strategy pattern via `SiteRule` dataclasses. Each `SiteRule` defines a different extraction strategy (CSS selectors, optional XPath expressions, removal selectors) for one website family. `get_rule_for_url()` selects the appropriate strategy based on the target URL's domain, falling back to a generic rule when no specific match exists. Adding support for a new site is therefore additive: define a new `SiteRule` in `site_rules.py`; nothing else changes.

### 8.2.3 Pipeline Pattern

The overall backend architecture follows the Pipeline pattern, where data flows sequentially through independent processing stages:

```text
Text → NLP Analysis → Evidence Retrieval → Scoring → Response
```

Each stage has a well-defined interface and can be tested, replaced, or extended independently.

### 8.2.4 Factory Pattern

The `create_session()` function in `anti_crawl.py` acts as a factory for pre-configured `requests.Session` objects with retry logic, backoff strategies, and optional proxy support. Callers do not need to know how the retry adapter or header rotation is wired up.

### 8.2.5 Facade Pattern

The `analyze_text()` and `analyze_sentence()` functions in `nlp_api.py` serve as facades that hide the complexity of the multi-model NLP pipeline behind simple, unified interfaces for external consumers. The same applies to `scrape_url` / `scrape_url_sync`, which hide URL validation, rule selection, anti-crawl session creation, fetching, and parsing behind a single entry point.

## 8.3 Error Handling Conventions

### 8.3.1 Backend

- **API Layer**: FastAPI's built-in exception handling combined with Pydantic validation ensures malformed requests return proper HTTP `422` responses without bespoke error code.
- **Service Functions**: All service-level functions use `try/except` blocks and return error information within the response structure rather than raising unhandled exceptions. This keeps the API layer thin and allows the frontend to surface errors inline.

  ```python
  # Pattern used across all service modules
  try:
      # ... processing ...
      return {"success": True, "data": result}
  except Exception as e:
      logger.error(f"Error: {e}")
      return {"success": False, "error": str(e)}
  ```

- **Graceful Degradation**: When optional services fail (e.g. the semantic similarity model is not loadable, or Groq is unreachable but Ollama is), the system falls back to default values or alternative implementations rather than crashing.

### 8.3.2 Frontend

- **Loading States**: All async operations display loading indicators in `ResultClient`.
- **Error States**: Failed API calls display user-friendly error messages with a "Return to Home" link.
- **Cache Fallback**: If cached results exist in `sessionStorage`, they are displayed immediately without re-fetching, and the network call is only attempted on a cache miss.
- **Share Authentication**: Every share-modifying route validates `owner_uid` server-side. Mismatches return `403`, never `401` (which is reserved for password verification failures).

## 8.4 Logging Conventions

The backend uses Python's built-in `logging` module with a consistent format across services:

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

Log levels are used as follows:

- `INFO` — Normal operation milestones (model loaded, request received, results returned, retrieval count).
- `WARNING` — Non-critical issues (fallback behaviour triggered, optional feature unavailable, semantic model failed to load).
- `ERROR` — Operation failures that require attention (LLM error, scraper fetch failure).
- `DEBUG` — Detailed execution traces (selector matching, sleep durations, prompt content).

## 8.5 Code Documentation Conventions

### 8.5.1 Python

- Module-level and complex function documentation uses triple-quoted **docstrings** with the `Args / Returns / Example` sections that Hugging Face / spaCy users will recognise.
- Inline comments are written above the line(s) they describe, not at the end, and are reserved for non-obvious behaviour.
- Public exports of a package are listed in `__init__.py`'s `__all__`, so test files (`test_api_init.py`) can assert the surface contract.

### 8.5.2 TypeScript

Public functions and components use JSDoc-style `/** ... */` comments, e.g.:

```typescript
/**
 * Get the letter grade for a score
 */
export function getScoreGrade(score: number): string { ... }
```

## 8.6 Git Workflow and Commit Conventions

The project follows the documented Git workflow in `CONTRIBUTE.md`.

### 8.6.1 Branch Strategy

| Branch | Purpose | Permissions |
|---|---|---|
| `main` | Production-ready stable code | Admin merge only |
| `frontend/dev` | Frontend integration branch | Frontend team PR/MR |
| `backend/dev` | Backend integration branch | Backend team PR/MR |

### 8.6.2 Branch Naming

Format: `[scope]/[type]/[description]`

Examples:

- `frontend/feat/login-page`
- `backend/fix/user-api-error`
- `frontend/refactor/button-component`

### 8.6.3 Commit Messages

Commits follow the **Conventional Commits** specification.

Format: `type: subject`

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`.

## 8.7 Maintainability Guidelines

When extending the codebase, prefer the following practices.

- **Keep service boundaries clean.** New backend functionality should live in (or extend) one of the four service packages — do not add ad-hoc business logic to `main.py`. The API layer is for orchestration only.
- **Add a `SiteRule` rather than special-case logic in the parser.** Site-specific selectors belong in `site_rules.py`; the parser is generic.
- **Reuse the grading system.** Any frontend component that displays a numeric credibility score must derive its colour and letter from `lib/grading-system.ts` so that the design stays consistent.
- **Treat secrets as environment variables.** Never hard-code an API key. New required variables must be added to both this manual and the deployment platform's settings.
- **Mock heavyweight dependencies in tests.** Do not download models or hit the live Tavily/Groq APIs in unit tests; see [Chapter 9](./09-testing.md) for the established mocking pattern.
