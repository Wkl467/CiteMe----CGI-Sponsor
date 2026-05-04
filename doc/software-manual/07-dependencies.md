# 7. Data, Frameworks, and External Dependencies

## 7.1 Backend Frameworks and Infrastructure

These libraries form the server and runtime foundation.

| Library | Version | Role |
|---|---|---|
| FastAPI | 0.124.2 | Primary REST API framework — routing, validation, dependency injection. |
| Uvicorn | 0.38.0 | ASGI server running the FastAPI application. |
| Starlette | 0.50.0 | HTTP toolkit underlying FastAPI (CORS, routing). |
| Pydantic | 2.12.5 | Request/response schema validation (`RetrievalRequest`, `ReferenceModel`, etc.). |
| python-dotenv | 1.2.1 | Loads API keys and configuration from a `.env` file at startup. |
| anyio / asyncio | 4.12.0 | Async runtime; `asyncio.to_thread` is used to push blocking work off the FastAPI event loop. |
| pytest + pytest-asyncio | 9.0.2 / 1.3.0 | Unit and integration testing, including async route tests. |

## 7.2 Machine Learning Libraries and Pre-trained Models

The following libraries are loaded at server startup via the NLP API singleton and constitute the most memory-intensive dependencies (a minimum of 8 GB RAM is recommended).

| Library / Model | Version | Role |
|---|---|---|
| PyTorch | 2.9.1 | Deep learning framework underlying all transformer model inference. |
| Transformers (Hugging Face) | 4.57.3 | Loads and runs `facebook/bart-large-mnli` for zero-shot claim classification. |
| spaCy + `en_core_web_trf` | 3.8.11 / 3.8.0 | Sentence segmentation and named entity recognition. |
| KeyBERT | 0.9.0 | BERT-based keyword extraction for enriching search queries. |
| sentence-transformers | 5.1.2 | Generates embeddings via `all-MiniLM-L6-v2` for semantic similarity scoring. |
| scikit-learn / numpy / scipy | 1.8.0 / 2.3.5 / 1.16.3 | Cosine similarity and numerical operations used across ML components. |
| Hugging Face Hub | 0.36.0 | Downloads and caches pre-trained model weights. |

## 7.3 External Services and Web Scraping Libraries

Tavily and Groq are proprietary external services that require API keys. All other libraries listed here are open-source and installed locally via pip.

| Library / Service | Version | Role |
|---|---|---|
| Tavily API (`tavily`) | 1.1.0 | Proprietary web search service; retrieves evidence snippets and URLs per claim. Required. Docs: https://docs.tavily.com |
| Groq API (`groq`) | 0.37.1 | Proprietary cloud LLM inference for verdict generation (`llama-3.3-70b-versatile`). Falls back to local Ollama (`llama3.1:8b`) if absent. Docs: https://console.groq.com/docs |
| HTTPX | 0.28.1 | Async HTTP client (transitive dependency of several SDKs). |
| Requests | 2.32.5 | Synchronous HTTP client used by the web scraper and the Ollama fallback. |
| BeautifulSoup4 + lxml | 4.13.4 / 5.4.0 | HTML parsing and structured content extraction in the scraper. |
| aiohttp | 3.13.2 | Async HTTP support (transitive). |

## 7.4 Frontend Frameworks and Libraries

| Library | Version | Role |
|---|---|---|
| Next.js | 16.x | React framework with the App Router. |
| React | 19.x | UI component library. |
| TypeScript | 5.x | Static typing for the frontend codebase. |
| Tailwind CSS | 4.x | Utility-first styling. |
| `@radix-ui/react-navigation-menu` | 1.2.x | Accessible navigation primitives. |
| `@iconify/react` | 6.x | Universal icon framework. |
| `lucide-react` | 0.5x | Icon set used throughout the UI. |
| Motion (Framer Motion) | 12.x | Animation library. |
| `cobe` | 0.6.x | WebGL globe component used in the marketing sections. |
| `next-themes` | 0.4.x | Light/dark theme management. |
| `tailwind-merge` / `clsx` / `class-variance-authority` | 3.x / 2.x / 0.7.x | Tailwind class composition utilities. |
| `@supabase/supabase-js` | 2.x | Supabase client used in the share API routes. |
| VitePress | 2.x (alpha) | Documentation site generator (workspace root). |

## 7.5 Persistent Data Store

| Service | Role |
|---|---|
| Supabase (Postgres) | Hosts the `results_sharing` table that backs the link-sharing feature. The frontend connects via `@supabase/supabase-js` using the service role key. |

The `results_sharing` table schema is defined in [§10.4](./10-installation.md#104-database-setup) and conceptually models a single shared analysis: it stores a UUID primary key, a `share_code` (the dynamic route segment), the JSON result blob, the original input text, the owner UID, and an optional SHA-256 password hash.

## 7.6 Environment Variables

| Variable | Description | Required | Default |
|---|---|---|---|
| `TAVILY_API_KEY` | API key for Tavily search service. | Yes | — |
| `GROQ_API_KEY` | API key for Groq LLM service. | Yes (or Ollama) | — |
| `NEXT_PUBLIC_API_BASE_URL` | Backend API URL for the frontend. | No | `http://localhost:8000` |
| `SUPABASE_URL` | URL of the Supabase project. | Yes | — |
| `SUPABASE_SECRET_KEY` | Supabase service role key used by the share API routes. | Yes | — |

Backend variables should be stored in a `.env` file at the project root, loaded by `python-dotenv`. Frontend variables intended to reach the browser must be prefixed with `NEXT_PUBLIC_`; secret values such as `SUPABASE_SECRET_KEY` are read only inside Next.js server-side route handlers.

## 7.7 System Requirements

### 7.7.1 Minimum Hardware Requirements

| Resource | Minimum | Recommended |
|---|---|---|
| RAM | 8 GB | 16 GB |
| Disk Space | 5 GB (for ML models) | 10 GB |
| CPU | Multi-core x86_64 | Modern multi-core (4+ cores) |
| GPU | Not required (CPU inference) | NVIDIA GPU with CUDA support |

### 7.7.2 Software Requirements

| Software | Version |
|---|---|
| Python | 3.12+ |
| Node.js | 18+ (LTS recommended) |
| pnpm | 10.x |
| Docker | 20+ (for containerised deployment) |
| Git | 2.x |
