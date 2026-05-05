# 3. High-Level Structure and Architectural Design

## 3.1 Overview

The CiteMe codebase is organised around a linear processing pipeline in which text moves through a series of specialised services, each performing a distinct analytical step. The system separates concerns across five primary backend services and a dedicated frontend application that communicates with the backend exclusively through a REST API. Result sharing is layered on top of this pipeline as a small set of frontend API routes that read and write a managed Postgres database (Supabase).

## 3.2 Backend Services

The backend is built with FastAPI and exposes two primary endpoints. The main pipeline is triggered via `POST /retrieve-references`, which accepts raw text and orchestrates all downstream services. A secondary endpoint, `POST /crawler`, handles URL input by scraping the target page and returning its text content for subsequent analysis.

The five backend services are as follows.

**Information Extraction Service** — This is the entry point for all text analysis. It chains three sub-components — claim detection, entity extraction, and keyword extraction — into a unified pipeline. Input text is first segmented into sentences, then further split at conjunctions to isolate individual sub-claims. Each clause is passed through the zero-shot classifier to determine whether it is a verifiable claim. Entities and keywords extracted from each claim are used to enrich the subsequent web search queries.

**Evidence Retrieval Service** — This service accepts each detected claim and issues web searches via the Tavily API to find relevant sources. Retrieved results are scored for domain authority and semantic relevance, filtered to enforce source diversity (no more than two results from the same domain), and ranked by their combined weight score.

**Scoring Module** — This module takes each claim and its ranked evidence and passes them to a large language model for analysis. The LLM produces a verdict (`True`, `False`, or `Uncertain`), a reasoning explanation, and a base truth score. The module then applies a quality multiplier derived from the proportion of high-quality sources in the evidence set, adjusting the final truth score accordingly.

**Web Scraper Service** — This service handles URL-based input. It fetches page content using the `requests` library wrapped in anti-crawl mitigations (user-agent rotation, randomised delays, retry with backoff), applies site-specific parsing rules where available, and returns a structured object containing title, body text, author, and publication date.

**NLP API** — A thin singleton wrapper around the Information Extraction Service, ensuring that large transformer models are loaded into memory only once at application startup and reused for all subsequent requests, avoiding repeated expensive model initialisation.

## 3.3 Frontend Application

The frontend is a Next.js 16 TypeScript application structured around a set of user-facing features, each backed by one or more pages that communicate with the backend API.

**Grading System** — A centralised utility maps numeric truth scores to letter grades (A through F), colour classes, and display labels. It is used consistently across the results page, the shared result page, and all graded text components to ensure uniform visual rendering throughout the application.

**Link Sharing** — After analysis, a user may share their results via a share button on the results page. The system generates a unique share code, persists the full result set and original input text to the database, and returns a shareable URL of the form `/share/[share_code]`. The share code serves both as the URL path and as a unique key in the `results_sharing` table. Recipients access the result through a read-only shared result page.

**Password Protection** — Shared results can be optionally password-protected by the owner. When a password is set, it is hashed (SHA-256) before storage. Visitors are prompted to enter the password before the analysis is displayed. The owner, identified by a browser-stored UID generated on first use, can add, change, or remove protection at any time via the privacy settings on the results page. Ownership is verified server-side before any privacy update is applied.

## 3.4 Core Data Flow

All user interactions follow a single linear pipeline. Input enters the system as either raw text or a URL, moves through a sequence of analysis stages, and returns a fully scored, human-readable credibility report. If the input is a URL, the content of the target page is first extracted and converted into plain text before entering the main pipeline. From that point, text input and URL input follow the same path.

The text is segmented into individual clauses, and each is assessed to determine whether it makes a verifiable factual claim. For each detected claim, contextual information is extracted to improve the quality of evidence retrieval. Evidence is then gathered from external sources and ranked by relevance and credibility. A large language model analyses each claim against its evidence and produces a verdict, a truth score, and a plain-language reasoning summary.

All results are assembled and returned to the user interface, where each segment of the original text is displayed alongside its grade and supporting sources. Each stage is independent and directly feeds output into the next stage.

| Stage | Description | Output |
|---|---|---|
| 1. Input | The user submits free-form text or a URL through the interface. | Raw text or URL |
| 2. Content Extraction | If a URL is provided, the target page is fetched and its main body text is extracted. | Normalised plain text |
| 3. Segmentation | Text is split into sentences, then further broken down to isolate individual clauses for analysis. | List of clauses |
| 4. Claim Detection | Each clause is classified as either a verifiable factual claim or a non-claim. | Labelled claim / non-claim list |
| 5. Enrichment | For each detected claim, named entities and keywords are extracted to produce richer, more targeted search queries. | Entities and keywords per claim |
| 6. Evidence Retrieval | Enriched queries are used to search for relevant sources. Results are scored for relevance and credibility, then ranked accordingly. | Ranked, scored evidence per claim |
| 7. Scoring | Each claim is assessed against its evidence. A verdict is produced alongside a truth score and a plain explanation of the reasoning. | Verdict, truth score, reasoning |

## 3.5 Feature Data Flow

### 3.5.1 Share Flow

When a user clicks the share button, the frontend sends the result data and the owner's browser-stored UID to a `POST /api/share` route. The backend (a Next.js API route) writes the result set to Supabase under the supplied share code and returns the persisted record. The owner identifier is saved alongside the result so that the creator can be authenticated for future privacy updates.

### 3.5.2 View Shared Result Flow

When a recipient opens a share link, the frontend requests the result by share code from `GET /api/share/[share_code]`. The route looks up the entry in the database. The result is returned immediately if no password is set. If a password is set and the requester's owner UID does not match the record, the API returns a `requiresPassword: true` flag, and the frontend displays a password prompt. The submitted password is hashed and verified server-side via `POST /api/share/verify` before the result is released.

### 3.5.3 Sequence Diagram

The end-to-end sequence covering the analysis pipeline, the share flow, and the view-shared-result flow is shown below.

![Sequence diagram for analyse, share, and view-shared-result flows](images/sequence-diagram.png)
## 3.6 Use Cases

The principal use cases supported by the system are summarised below.

![Principal use cases supported by the system](images/usecase-diagram.png)
## 3.7 Logical Architecture

The system is composed of six logical layers, each with a well-defined responsibility and a clean interface to adjacent layers. Each layer consumes the output of the previous one, making it straightforward to flow data through the system and to extend individual stages without affecting the rest of the pipeline.

| Layer | Responsibility | Key Components |
|---|---|---|
| Claim Identification | Classifies text clauses as claims or non-claims | BART zero-shot classifier, clause splitter |
| Information Enrichment | Extracts entities and keywords to improve search | spaCy NER, KeyBERT |
| Evidence Gathering | Retrieves, ranks, and filters web sources | Tavily API, semantic scoring, domain tiers |
| Assessment | Generates verdict, reasoning, and truth score | Groq / Ollama LLM, quality multiplier |
| Presentation | Formats scores for display | Grading system, colour map, React components |
| Link Sharing | Saves and retrieves shared results with optional password protection | Share API routes, Supabase, share button, shared result page |

## 3.8 Physical Architecture

The physical structure of the repository directly reflects the logical layers above. Each backend service is self-contained within its own directory, with clearly defined entry points and internal modules. The frontend is maintained as a separate application in `frontend/`, and the documentation site lives in `doc/`.

### 3.8.1 API Entry Point

The main application file wires together all services and handles routing, middleware, and request/response models.

| File | Description |
|---|---|
| `backend/main.py` | FastAPI application entry point. Defines endpoints, CORS middleware, and Pydantic request/response models. |

### 3.8.2 Information Extraction Layer

Responsible for segmenting input text, detecting claims, extracting entities, and identifying keywords. All sub-components are exposed through a single singleton interface.

| File | Description |
|---|---|
| `services/Information_Extraction/claim_detection.py` | BART zero-shot classifier. Scores each clause as a claim or non-claim. |
| `services/Information_Extraction/entity_extraction.py` | spaCy-based entity extraction (persons, orgs, locations, dates). |
| `services/Information_Extraction/keyword_extraction.py` | KeyBERT keyword extractor for enriching search queries. |
| `services/Information_Extraction/nlp_pipeline.py` | Orchestrates segmentation, claim detection, and enrichment in sequence. |
| `services/Information_Extraction/api/nlp_api.py` | Singleton public interface. Models are loaded once here and reused across all requests. |

### 3.8.3 Evidence Retrieval Layer

Handles all web search, evidence scoring, and LLM-based verdict generation. Retrieval and scoring are kept in separate modules to allow independent modification.

| File | Description |
|---|---|
| `services/Evidence_Retrieval/retrieval.py` | Issues Tavily searches, calculates semantic relevance and domain scores, enforces source diversity, and ranks results by combined weight. |
| `services/Evidence_Retrieval/scoring.py` | Passes each claim and its evidence to the LLM (Groq or Ollama). Returns verdict, reasoning, and adjusted truth score. |

### 3.8.4 Web Scraper Layer

Handles URL-based input by fetching, parsing, and structuring page content. Anti-crawl mitigations and site-specific rules are decoupled into separate modules.

| File | Description |
|---|---|
| `services/Web_Scraper/scraper.py` | Entry point. Coordinates fetching, rule selection, and parsing. |
| `services/Web_Scraper/anti_crawl.py` | Manages HTTP sessions, user-agent rotation, and randomised delays. |
| `services/Web_Scraper/parser.py` | Extracts title, body, author, and date from raw HTML using BeautifulSoup. |
| `services/Web_Scraper/site_rules.py` | Defines domain-specific CSS selector rules (`SiteRule`) for known sites. |

### 3.8.5 Frontend Layer

The frontend application handles user input, communicates with the API, and renders results. The grading system is the single source of truth for score-to-grade mapping across all components.

| File | Description |
|---|---|
| `frontend/app/page.tsx` | Landing page. Accepts free-form text or URL input and submits to the backend. |
| `frontend/app/result/[rid]/page.tsx` | Result page wrapper that extracts the dynamic `rid` route segment. |
| `frontend/app/result/[rid]/ResultClient.tsx` | Client component that fetches, caches, and renders the full claim-by-claim analysis with colour-coded grading. |
| `frontend/lib/grading-system.ts` | Centralised grade thresholds, letter grades, and colour mappings (A–F). |
| `frontend/components/ui/graded-text.tsx` | Reusable text component that applies a grade colour and superscript. |

### 3.8.6 Link Sharing Layer

Handles all aspects of result sharing. Next.js API routes manage reading and writing to Supabase, while the shared result page handles the user-facing side. Privacy settings, including optional password protection, are managed through a dedicated route.

| File | Description |
|---|---|
| `frontend/app/api/share/route.ts` | `POST` handler. Saves analysis results to Supabase with a share code and owner UID. |
| `frontend/app/api/share/[share_code]/route.ts` | `GET` handler. Retrieves a shared result by share code and returns whether password protection is enabled. |
| `frontend/app/api/share/verify/route.ts` | `POST` handler. Verifies a submitted password against the stored hash for a protected share. |
| `frontend/app/api/share/privacy/route.ts` | `POST` handler. Updates privacy settings (adds or removes password protection) for an existing share. |
| `frontend/app/share/[share_code]/page.tsx` | Shared result display page. Fetches and renders a saved analysis for a recipient visiting a share link. |
| `frontend/app/result/[rid]/ResultClient.tsx` | Triggers result saving and surfaces the shareable URL inline on the results page. |

### 3.8.7 Architectural Diagram

The component-level architecture, including the inbound HTTP entry point, the four backend service blocks, the frontend page tree, and the share-related Supabase integration, is shown below.

![Component architecture: backend services, frontend pages, share API, Supabase, and external services](images/architecture-diagram.png)

## 3.9 Key Design Patterns

The following design patterns are used throughout the codebase to build layers individually and to integrate the functionality and use of different layers.

**Singleton Pattern** — Used in `nlp_api.py` to load transformer models once at startup and share them across all requests, avoiding repeated expensive model initialisation costs.

**Pipeline Pattern** — The NLP, retrieval, and scoring stages are chained sequentially. Each stage consumes the output of the previous one, making the flow easy to reason about and extend.

**Strategy Pattern** — The web scraper selects an extraction strategy at runtime via `SiteRule` objects in `site_rules.py`. Each rule encapsulates the CSS selectors, optional XPath expressions, and removal selectors for a single website family, and `get_rule_for_url()` dispatches to the appropriate one.

**Facade Pattern** — `analyze_text()` and `analyze_sentence()` in `nlp_api.py` present a flat, unified interface that hides the internal coordination between sentence segmentation, claim detection, NER, and keyword extraction.

**Async/Await Concurrency** — Evidence retrieval uses Python's `asyncio` (and `asyncio.to_thread`) to run blocking calls off the FastAPI event loop, keeping long-running NLP and HTTP work non-blocking from the API layer.

**Client-Side State via Browser Storage** — The frontend persists the input text and analysis result in `sessionStorage` (keyed by RID) to avoid re-fetching results when the user navigates between pages, and persists a long-lived `owner_uid` in `localStorage` so that share-ownership survives across sessions.

## 3.10 Environment Configuration

The application is configured entirely through environment variables, keeping secrets out of source code. These should be defined in a `.env` file in the project root, which the backend loads automatically at startup via `python-dotenv`. Frontend secrets (Supabase keys) are read from the deployment platform's environment or from `frontend/.env.local`.

| Variable | Required | Description |
|---|---|---|
| `TAVILY_API_KEY` | Yes | API key for the Tavily web search service, required for the evidence retrieval pipeline. |
| `GROQ_API_KEY` | Yes (or Ollama) | API key for Groq cloud LLM inference. If absent, the scoring module falls back to local Ollama. |
| `NEXT_PUBLIC_API_BASE_URL` | No | The base URL the frontend uses to reach the backend API. Defaults to `http://localhost:8000`. |
| `SUPABASE_URL` | Yes | URL of the Supabase project. Required for the link-sharing feature. |
| `SUPABASE_SECRET_KEY` | Yes | Supabase service role key used server-side by the share API routes. Required for link sharing. |

For local development, create a `.env` file manually with the variables above. In production, all variables should be injected through the deployment platform rather than committed to source control.
