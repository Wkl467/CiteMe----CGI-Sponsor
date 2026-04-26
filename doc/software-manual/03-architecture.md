# 3. System Architecture

## 3.1 High-Level Overview

CiteMe follows a **client-server architecture** with a clear separation between the frontend presentation layer and the backend processing pipeline. The backend is further decomposed into three loosely-coupled service modules that form a sequential data processing pipeline.

```
┌─────────────────────────────────────────────────────────────────┐
│                        User (Browser)                           │
└──────────────────────────┬──────────────────────────────────────┘
                           │  HTTPS
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Frontend (Next.js / React)                    │
│                                                                 │
│  ┌──────────┐  ┌───────────────┐  ┌──────────────────────────┐ │
│  │ Home Page│  │ Result Client │  │ Grading System / UI Lib  │ │
│  └──────────┘  └───────────────┘  └──────────────────────────┘ │
└──────────────────────────┬──────────────────────────────────────┘
                           │  HTTP POST /retrieve-references
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Backend (FastAPI)                              │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    main.py (API Layer)                    │   │
│  │  POST /retrieve-references    POST /crawler    GET /     │   │
│  └──────┬───────────────────────────┬───────────────────────┘   │
│         │                           │                           │
│         ▼                           ▼                           │
│  ┌──────────────────┐  ┌─────────────────────────────────┐     │
│  │   Information     │  │        Web Scraper              │     │
│  │   Extraction      │  │  (scraper, parser, anti_crawl,  │     │
│  │   (NLP Pipeline)  │  │   site_rules)                   │     │
│  └────────┬─────────┘  └─────────────────────────────────┘     │
│           │                                                     │
│           ▼                                                     │
│  ┌──────────────────┐                                           │
│  │   Evidence        │───────────▶ Tavily Search API            │
│  │   Retrieval       │                                          │
│  └────────┬─────────┘                                           │
│           │                                                     │
│           ▼                                                     │
│  ┌──────────────────┐                                           │
│  │   Scoring         │───────────▶ Groq API / Ollama (LLM)     │
│  │   (LLM + Hybrid)  │                                          │
│  └──────────────────┘                                           │
└─────────────────────────────────────────────────────────────────┘
```

## 3.2 Architectural Design Rationale

The architecture follows several established software engineering principles:

### 3.2.1 Separation of Concerns
Each backend service module has a single, well-defined responsibility:
- **Information Extraction** — Understands natural language and extracts structured data from raw text.
- **Evidence Retrieval** — Searches external sources and ranks evidence by quality and relevance.
- **Scoring** — Evaluates claim truthfulness using retrieved evidence and LLM reasoning.
- **Web Scraper** — Fetches and parses web page content with site-specific extraction rules.

### 3.2.2 Pipeline Architecture
The backend implements a **sequential processing pipeline**. Data flows linearly from text input through claim detection, evidence retrieval, and scoring, with each stage's output serving as the next stage's input.

### 3.2.3 API-First Design
The frontend communicates with the backend exclusively through well-defined REST endpoints. This enables independent development and deployment of the two layers and allows for future alternative clients (e.g., CLI tools, browser extensions).

### 3.2.4 Stateless Request Handling
Each API request is self-contained. No server-side session state is maintained between requests. Client-side session storage is used on the frontend for result caching only.

## 3.3 Component Interaction Diagram

The following sequence diagram illustrates the complete data flow for a single text analysis request:

```
User          Frontend           Backend API       NLP Pipeline      Evidence Retrieval    Scoring (LLM)
 │               │                    │                 │                    │                  │
 │──Enter Text──▶│                    │                 │                    │                  │
 │               │──POST /retrieve-──▶│                 │                    │                  │
 │               │   references       │                 │                    │                  │
 │               │                    │──analyze_text──▶│                    │                  │
 │               │                    │                 │──Sentence Segment──│                  │
 │               │                    │                 │──Claim Detection───│                  │
 │               │                    │                 │──Entity Extraction─│                  │
 │               │                    │                 │──Keyword Extract───│                  │
 │               │                    │◀──results───────│                    │                  │
 │               │                    │                 │                    │                  │
 │               │                    │  (for each claim)                    │                  │
 │               │                    │──retrieve_refs──────────────────────▶│                  │
 │               │                    │                                      │──Tavily API──▶   │
 │               │                    │                                      │◀─results─────    │
 │               │                    │                                      │──Semantic Sim──▶  │
 │               │                    │                                      │──Domain Score──▶  │
 │               │                    │                                      │──Diversity─────▶  │
 │               │                    │◀──ranked evidence────────────────────│                  │
 │               │                    │                                      │                  │
 │               │                    │──check_claim────────────────────────────────────────────▶│
 │               │                    │                                                         │──LLM──▶
 │               │                    │                                                         │◀─────── 
 │               │                    │                                                         │──Post-──▶
 │               │                    │                                                         │  process
 │               │                    │◀──verdict + truth_score + reasoning─────────────────────│
 │               │                    │                                                         │
 │               │◀──JSON Response────│                 │                    │                  │
 │               │                    │                 │                    │                  │
 │               │──Render Results───▶│                 │                    │                  │
 │◀──Display────│                    │                 │                    │                  │
```

## 3.4 Physical Deployment Architecture

The system supports two deployment models:

### 3.4.1 Docker Deployment (Production)
```
┌───────────────────────────────────────┐
│          Docker Container             │
│  ┌─────────────────────────────────┐  │
│  │   Python 3.12-slim              │  │
│  │   FastAPI + Uvicorn (:7860)     │  │
│  │   spaCy (en_core_web_trf)      │  │
│  │   Transformers (BART-MNLI)     │  │
│  │   SentenceTransformers         │  │
│  └─────────────────────────────────┘  │
└───────────────────────┬───────────────┘
                        │
              Port 7860 │
                        ▼
                   Reverse Proxy / 
                   HuggingFace Spaces
```

### 3.4.2 Local Development
```
Terminal 1: Backend       Terminal 2: Frontend
┌──────────────────┐     ┌──────────────────┐
│  uvicorn          │     │  next dev         │
│  main:app         │     │  localhost:3000   │
│  localhost:8000   │     │                  │
└──────────────────┘     └──────────────────┘
         │                        │
         └────────┬───────────────┘
                  │
         External Services:
         - Tavily API (TAVILY_API_KEY)
         - Groq API (GROQ_API_KEY)
         - [Optional] Ollama (localhost:11434)
```

## 3.5 Directory Structure

```
team38_project/
├── backend/                          # Python backend application
│   ├── __init__.py
│   ├── main.py                       # FastAPI entry point & route definitions
│   └── services/                     # Business logic modules
│       ├── Information_Extraction/   # NLP Pipeline service
│       │   ├── claim_detection.py    # Zero-shot claim classifier
│       │   ├── entity_extraction.py  # spaCy NER wrapper
│       │   ├── keyword_extraction.py # KeyBERT keyword extractor
│       │   ├── nlp_pipeline.py       # Orchestrator for all NLP components
│       │   ├── api/
│       │   │   ├── __init__.py       # Public API exports
│       │   │   └── nlp_api.py        # Unified analysis interface
│       │   └── tests/                # Unit tests for NLP components
│       ├── Evidence_Retrieval/       # Search & scoring service
│       │   ├── retrieval.py          # Tavily search + evidence ranking
│       │   ├── scoring.py            # LLM-based hybrid scoring
│       │   ├── cli.py                # Command-line interface
│       │   └── test_all.py           # Integration tests
│       └── Web_Scraper/              # Web content extraction service
│           ├── __init__.py           # Package exports
│           ├── scraper.py            # Orchestrator (validate → fetch → parse)
│           ├── parser.py             # HTML parsing with CSS/XPath selectors
│           ├── anti_crawl.py         # Headers, delays, retries, proxies
│           ├── site_rules.py         # Per-site extraction rules
│           └── test_scraper.py       # Unit tests
├── frontend/                         # Next.js frontend application
│   ├── app/
│   │   ├── layout.tsx                # Root layout with navigation & footer
│   │   ├── page.tsx                  # Home page with text input
│   │   ├── globals.css               # Global Tailwind CSS styles
│   │   └── result/[rid]/
│   │       ├── page.tsx              # Result page wrapper
│   │       └── ResultClient.tsx      # Client-side result fetching & rendering
│   ├── components/ui/                # Reusable UI components
│   ├── lib/
│   │   ├── grading-system.ts         # Score-to-grade mapping logic
│   │   └── utils.ts                  # Tailwind CSS utility helpers
│   └── public/images/                # Static image assets
├── doc/software-manual/              # This documentation
├── Dockerfile                        # Docker build configuration
├── requirements.txt                  # Python dependencies
├── package.json                      # Root-level package metadata
└── CONTRIBUTE.md                     # Git workflow & conventions guide
```
