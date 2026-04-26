# 8. Coding Conventions and Design Patterns

## 8.1 General Conventions

### 8.1.1 Language Standards

| Layer | Language | Style Guide |
|---|---|---|
| Backend | Python 3.12 | PEP 8, type hints for function signatures |
| Frontend | TypeScript (strict) | ESLint with Next.js recommended config |
| Documentation | Markdown | Standard Markdown with consistent heading hierarchy |

### 8.1.2 File and Directory Naming

- **Python modules**: `snake_case.py` (e.g., `claim_detection.py`, `nlp_pipeline.py`)
- **Python packages**: `PascalCase` directories (e.g., `Information_Extraction/`, `Evidence_Retrieval/`)
- **TypeScript files**: `kebab-case.tsx` for components (e.g., `graded-text.tsx`), `camelCase.ts` for utilities (e.g., `grading-system.ts`)
- **Next.js pages**: Follow App Router conventions (`page.tsx`, `layout.tsx`)
- **Test files**: Prefixed with `test_` (Python) following pytest conventions

### 8.1.3 Import Organisation

Python imports follow the standard PEP 8 ordering:
1. Standard library imports
2. Third-party library imports
3. Local application imports

Within each group, imports are ordered alphabetically where practical.

## 8.2 Design Patterns Used

### 8.2.1 Singleton Pattern

The NLP Pipeline in `nlp_api.py` uses the Singleton pattern to ensure that heavyweight ML models (spaCy, BART, KeyBERT) are loaded exactly once per process. This is implemented via module-level global variables (`_nlp_pipeline`, `_pipeline_initialized`) and a lazy-initialisation function `_initialize_pipeline()`.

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

The Web Scraper uses the Strategy pattern via `SiteRule` objects. Each `SiteRule` defines a different extraction strategy (CSS selectors, XPath expressions, removal rules) for a specific website. The `get_rule_for_url()` function selects the appropriate strategy based on the target URL's domain.

### 8.2.3 Pipeline Pattern

The overall backend architecture follows the Pipeline pattern, where data flows sequentially through independent processing stages:

```
Text → NLP Analysis → Evidence Retrieval → Scoring → Response
```

Each stage has a well-defined interface and can be tested, replaced, or extended independently.

### 8.2.4 Factory Pattern

The `create_session()` function in `anti_crawl.py` acts as a factory for creating pre-configured `requests.Session` objects with retry logic, backoff strategies, and optional proxy support.

### 8.2.5 Facade Pattern

The `analyze_text()` and `analyze_sentence()` functions in `nlp_api.py` serve as facades that hide the complexity of the multi-model NLP pipeline behind simple, unified interfaces for external consumers.

## 8.3 Error Handling Conventions

### 8.3.1 Backend

- **API Layer**: FastAPI's built-in exception handling with Pydantic validation ensures malformed requests return proper HTTP 422 responses.
- **Service Functions**: All service functions use try/except blocks and return error information within the response structure rather than raising unhandled exceptions.

  ```python
  # Pattern used across all service modules
  try:
      # ... processing ...
      return {"success": True, "data": result}
  except Exception as e:
      logger.error(f"Error: {e}")
      return {"success": False, "error": str(e)}
  ```

- **Graceful Degradation**: When optional services fail (e.g., semantic model not loaded), the system falls back to default values rather than crashing.

### 8.3.2 Frontend

- **Loading States**: All async operations display loading indicators.
- **Error States**: Failed API calls display user-friendly error messages with a "Return to Home" link.
- **Cache Fallback**: If cached results exist, they are displayed immediately without re-fetching.

## 8.4 Logging Conventions

The backend uses Python's built-in `logging` module with a consistent format:

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

Log levels are used as follows:
- `INFO` — Normal operation milestones (model loaded, request received, results returned)
- `WARNING` — Non-critical issues (fallback behaviour triggered, optional feature unavailable)
- `ERROR` — Operation failures that require attention
- `DEBUG` — Detailed execution traces (selector matching, sleep durations)

## 8.5 Code Documentation Conventions

### 8.5.1 Python

Functions use a combination of:
- **Javadoc-style comments** (in `#` comment blocks) for parameters and return values:
  ```python
  # /**
  #  * Brief description.
  #  *
  #  * @param name description
  #  * @return description
  #  */
  ```
- **Python docstrings** (triple-quoted) for module-level and complex function documentation using the Args/Returns format.

### 8.5.2 TypeScript

Functions use JSDoc-style `/** ... */` comments for interface documentation:
```typescript
/**
 * Get the letter grade for a score
 */
export function getScoreGrade(score: number): string { ... }
```

## 8.6 Git Workflow and Commit Conventions

The project follows a documented Git workflow (see `CONTRIBUTE.md`):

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

Follow the **Conventional Commits** specification:

Format: `type: subject`

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`
