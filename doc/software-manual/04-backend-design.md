# 4. Backend Design and Implementation

## 4.1 API Layer (`main.py`)

The API layer is the single entry point for all backend functionality. It is implemented using **FastAPI** and exposes the following endpoints:

| Method | Endpoint | Request Body | Response | Description |
|---|---|---|---|---|
| `GET` | `/` | — | `{"status": "...", "version": "..."}` | Health check / status |
| `POST` | `/retrieve-references` | `{"text": "..."}` | `RetrievalResponse` | Full pipeline: NLP → retrieval → scoring |
| `POST` | `/crawler` | `{"url": "..."}` | `ScrapeResponse` | Scrape and extract content from a URL |

### 4.1.1 Request / Response Models

All request and response schemas are defined as **Pydantic** models, ensuring automatic validation, serialisation, and OpenAPI documentation generation.

```
RetrievalRequest
  └── text: str

RetrievalResponse
  └── retrieved_references: List[ReferenceModel]

ReferenceModel
  ├── claim: str
  ├── is_claim: bool
  ├── verdict: str
  ├── truth_score: float
  ├── reasoning: str
  └── references: List[Dict[str, Any]]

ScrapeRequest
  └── url: str

ScrapeResponse
  ├── url: str
  ├── title: str
  ├── content: str
  ├── author: str
  ├── date: str
  ├── rule_used: str
  ├── success: bool
  └── error: str
```

### 4.1.2 Pipeline Orchestration

The `/retrieve-references` endpoint orchestrates the full pipeline:

1. **Text Analysis** — Calls `analyze_text()` from the NLP API to segment and classify sentences.
2. **Claim Filtering** — Separates identified claims from non-claims.
3. **Evidence Retrieval** — Passes claims to `retrieval.retrieve_references()` (async).
4. **Scoring** — For each claim, calls `scoring.check_claim()` with the retrieved evidence.
5. **Response Assembly** — Combines all results into a unified `RetrievalResponse`.

Non-claim sentences are included in the response with `is_claim=False`, `verdict="Not Applicable"`, and `truth_score=0.0`.

### 4.1.3 CORS Configuration

Cross-Origin Resource Sharing (CORS) is configured to accept all origins (`allow_origins=["*"]`) to facilitate development and deployment on platforms like HuggingFace Spaces where the frontend and backend may be served from different origins.

### 4.1.4 Model Warmup

At application startup, the `startup_event` handler invokes `analyze_text()` with a dummy string to trigger lazy loading of all NLP models (spaCy, BART, KeyBERT). This ensures the first real request does not incur a multi-second model loading delay.

---

## 4.2 Information Extraction Service

The Information Extraction service is responsible for understanding natural language text. It is composed of four modules that are orchestrated by an NLP pipeline.

### 4.2.1 Component Class Diagram

```
┌─────────────────────────────────────────┐
│            NLPPipeline                   │
│  (nlp_pipeline.py)                       │
├─────────────────────────────────────────┤
│ - claim_detector: ClaimDetector          │
│ - entity_extractor: EntityExtractor      │
│ - keyword_extractor: KeywordExtractor    │
│ - spacy_nlp: spaCy Language Model        │
├─────────────────────────────────────────┤
│ + process_text(text) → dict              │
└────────┬───────────┬───────────┬────────┘
         │           │           │
         ▼           ▼           ▼
┌─────────────┐ ┌──────────┐ ┌───────────────┐
│ClaimDetector│ │EntityExtr│ │KeywordExtract │
│             │ │actor     │ │or             │
├─────────────┤ ├──────────┤ ├───────────────┤
│- classifier │ │- nlp     │ │- model        │
│- labels     │ │          │ │               │
├─────────────┤ ├──────────┤ ├───────────────┤
│+ is_claim() │ │+ extract │ │+ extract_     │
│- _penalize_ │ │  ()      │ │  keywords()   │
│  opinion()  │ │          │ │               │
└─────────────┘ └──────────┘ └───────────────┘
```

### 4.2.2 Claim Detection (`claim_detection.py`)

**Model**: `facebook/bart-large-mnli` (Hugging Face zero-shot classification pipeline)

**Algorithm (Pseudo-code)**:

```
FUNCTION is_claim(sentence):
    result ← zero_shot_classify(sentence, labels=["factual claim", "opinion/comment"])
    score ← result.scores["factual claim"]

    // Apply opinion heuristic penalty
    IF sentence contains any OPINION_CUE (e.g., "I think", "probably", "should"):
        score ← score × 0.4

    // Apply question penalty
    IF sentence contains "?":
        score ← score × 0.6

    RETURN (score ≥ 0.40, score)
```

**Opinion Cues**: A predefined list of 15 phrases (e.g., "i think", "i believe", "probably", "should", "beautiful") that trigger a penalty multiplier. This heuristic significantly reduces false positives for subjective statements.

**Threshold**: A sentence is classified as a claim if its adjusted factual score is ≥ 0.40.

### 4.2.3 Entity Extraction (`entity_extraction.py`)

**Model**: `en_core_web_trf` (spaCy transformer-based NER model)

Extracts named entities from sentences and returns them as `(text, label)` tuples. Supported entity types include `PERSON`, `ORG`, `GPE` (geopolitical entity), `DATE`, `MONEY`, `NORP` (nationality/religious/political group), and others defined by the spaCy NER model.

### 4.2.4 Keyword Extraction (`keyword_extraction.py`)

**Model**: KeyBERT (BERT-based keyword extraction)

Extracts the top-N most relevant keywords from a sentence using cosine similarity between the document embedding and candidate n-gram embeddings. The default is `top_n=5`.

### 4.2.5 Unified API (`api/nlp_api.py`)

The `nlp_api.py` module provides a simplified public interface for external consumers. It uses the **Singleton pattern** to ensure the NLP pipeline (and its heavyweight models) is loaded only once per process.

**Key Functions**:

| Function | Description |
|---|---|
| `analyze_text(text, ...)` | Full text analysis: segments text into sentences/clauses, then runs claim detection, entity extraction, and keyword extraction on each. |
| `analyze_sentence(sentence, ...)` | Analyses a single sentence (no segmentation). |
| `get_keywords_only(text, top_n)` | Extracts only keywords from text (lightweight). |

**Clause Splitting**: Before individual analysis, compound sentences are split at conjunctions ("and", "but") into separate clauses using a heuristic rule: clauses shorter than 5 words are kept merged to avoid fragmenting short coordinated structures.

---

## 4.3 Evidence Retrieval Service

### 4.3.1 Retrieval (`retrieval.py`)

The retrieval module uses the **Tavily Search API** to find web-based evidence for each claim.

**Algorithm (Pseudo-code)**:

```
FUNCTION retrieve_references(claims):
    FOR EACH claim IN claims:
        results ← tavily.search(claim, max_results=5, depth="advanced")

        FOR EACH result IN results:
            domain_score ← calculate_evidence_weight(result.url, result.title)
            semantic_score ← calculate_semantic_relevance(claim, result.snippet)
            weight ← (domain_score × 0.6) + (semantic_score × 0.4)

            IF semantic_score < 0.3:
                weight ← weight × 0.7    // Penalise irrelevant evidence

        Sort results by weight (descending)
        Apply source diversity filter (max 2 per domain)

    RETURN claim → references mapping
```

### 4.3.2 Domain Credibility Scoring

Sources are categorised into three tiers:

| Tier | Score Range | Examples |
|---|---|---|
| High Credibility | 0.90 – 1.00 | `.gov`, `.edu`, `reuters.com`, `bbc.com`, `nature.com`, `nih.gov`, `nytimes.com` |
| Medium Credibility | 0.65 – 0.90 | `wikipedia.org`, `.org`, `theguardian.com`, `bloomberg.com` |
| Low Credibility | 0.20 – 0.40 | `reddit.com`, `quora.com`, `medium.com`, `wordpress.com`, blog/forum sites |
| Default | 0.60 | Unknown domains |

### 4.3.3 Semantic Relevance Scoring

Uses the `all-MiniLM-L6-v2` sentence transformer model to compute cosine similarity between claim and evidence snippet embeddings. Returns a value in [0.0, 1.0]. Falls back to a default value of 0.75 if the model fails to load.

### 4.3.4 Source Diversity Enforcement

The `enforce_source_diversity()` function limits references to a maximum of 2 per unique domain. References are already sorted by weight, so the highest-quality entries from each domain are retained.

---

## 4.4 Scoring Service (`scoring.py`)

The scoring module implements a **hybrid scoring** approach: the LLM provides a qualitative verdict and quantitative truth score, which are then adjusted by system-calculated quality factors.

### 4.4.1 Scoring Algorithm (Pseudo-code)

```
FUNCTION check_claim(claim, references):
    IF references IS EMPTY:
        RETURN {truth_score: 0.0, verdict: "No Evidence"}

    // Step 1: Evidence reliability analysis
    reliability ← analyze_evidence_reliability(references, claim)
    avg_weight ← AVERAGE(ref.weight FOR ref IN references)

    // Step 2: Build evidence context (top 5 references)
    evidence_text ← format evidence with quality labels

    // Step 3: LLM analysis
    llm_response ← groq_analyze(prompt, evidence_text, claim)
    Parse verdict, llm_score, reasoning FROM llm_response

    // Step 4: Post-processing adjustment
    quality_factor ← 0.7 + (0.3 × avg_weight)
    IF |references| < 3:
        quality_factor ← MAX(quality_factor, 0.85)

    final_score ← llm_score × quality_factor × reliability.multiplier
    final_score ← CLAMP(final_score, 0.0, 1.0)

    RETURN {truth_score: final_score, verdict, reasoning}
```

### 4.4.2 Evidence Reliability Analysis

The `analyze_evidence_reliability()` function evaluates source consensus:

| Unique High-Quality Sources (domain_score ≥ 0.85) | Multiplier |
|---|---|
| ≥ 4 | 1.00 |
| 3 | 0.97 |
| 2 | 0.95 |
| 1 | 0.90 |
| 0 | 0.85 |

### 4.4.3 LLM Integration

The system supports two LLM backends:

1. **Groq API** (primary, for team testing): Calls `llama-3.3-70b-versatile` model via the Groq cloud API. Requires `GROQ_API_KEY` environment variable.
2. **Local Ollama** (fallback): Calls `llama3.1:8b` model via a local Ollama server at `http://localhost:11434`. No API key required.

The LLM is prompted with structured instructions and a strict output format (`VERDICT`, `TRUTH_SCORE`, `REASONING`) to ensure parseable responses. Temperature is set to 0.1 for consistency.

---

## 4.5 Web Scraper Service

The Web Scraper service provides targeted content extraction from web pages. It is designed with a **Strategy pattern** where different `SiteRule` objects define extraction strategies for different websites.

### 4.5.1 Scraping Pipeline

```
URL Input → Validate → Determine SiteRule → Fetch (anti-crawl) → Parse HTML → Structured Output
```

### 4.5.2 Site Rules

Pre-configured extraction rules exist for 10 major websites:

| Rule Name | Domains |
|---|---|
| Wikipedia | `wikipedia.org` |
| BBC News | `bbc.com`, `bbc.co.uk` |
| CNN | `cnn.com`, `edition.cnn.com` |
| Reuters | `reuters.com` |
| The Guardian | `theguardian.com` |
| New York Times | `nytimes.com` |
| Medium | `medium.com`, `towardsdatascience.com` |
| AP News | `apnews.com` |
| Washington Post | `washingtonpost.com` |
| ArXiv | `arxiv.org` |
| GitHub | `github.com` |
| Stack Overflow | `stackoverflow.com`, `stackexchange.com` |

A **Fallback Rule** with generic selectors is applied when no specific rule matches.

### 4.5.3 Anti-Crawl Module (`anti_crawl.py`)

Implements the following countermeasures:

| Feature | Implementation |
|---|---|
| **User-Agent Rotation** | Pool of 10 desktop + 3 mobile User-Agent strings, randomly selected per request |
| **Realistic Headers** | Full browser-like HTTP headers including `Accept`, `Accept-Language`, `Sec-Fetch-*` |
| **Random Delays** | Random sleep of 0.5–2.0 seconds between requests |
| **Retry with Backoff** | Up to 3 retries with 0.5× exponential backoff for status codes 429, 500, 502, 503, 504 |
| **Proxy Support** | Optional HTTP/HTTPS proxy configuration |
| **Encoding Detection** | Automatic apparent encoding detection when ISO-8859-1 is reported |

### 4.5.4 HTML Parser (`parser.py`)

The parser applies three extraction strategies in order of preference:

1. **CSS Selectors** (via BeautifulSoup) — Primary method
2. **XPath Expressions** (via lxml, optional) — Fallback for CSS failures
3. **Generic Fallback** — If site-specific rules yield no content, the fallback rule is tried

Extracted fields include: `title`, `content` (joined paragraphs), `author`, `date`, and `paragraphs` (list). Content cleaning includes whitespace normalisation and removal of navigation, footer, advertisement, and sidebar elements.

### 4.5.5 Data Model

```
ParsedContent (dataclass)
  ├── url: str
  ├── title: str
  ├── content: str
  ├── author: str
  ├── date: str
  ├── rule_used: str
  ├── success: bool
  ├── error: str
  └── paragraphs: List[str]
```
