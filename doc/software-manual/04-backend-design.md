# 4. Backend Design and Implementation

This chapter zooms into the backend modules described at a high level in [Chapter 3](./03-architecture.md). Each section explains the conceptual responsibility of the module, the public interface it exposes, and any non-trivial algorithms expressed as pseudo-code.

## 4.1 API Layer (`backend/main.py`)

The API layer is the single entry point for all backend functionality. It is implemented using **FastAPI** and exposes the following endpoints.

| Method | Endpoint | Request Body | Response | Description |
|---|---|---|---|---|
| `GET` | `/` | — | `{"status": "...", "version": "..."}` | Health check / status |
| `POST` | `/retrieve-references` | `{"text": "..."}` | `RetrievalResponse` | Full pipeline: NLP → retrieval → scoring |
| `POST` | `/crawler` | `{"url": "..."}` | `ScrapeResponse` | Scrape and extract content from a URL |

### 4.1.1 Request and Response Models

All request and response schemas are defined as **Pydantic** models, ensuring automatic validation, serialisation, and OpenAPI documentation generation.

![Pydantic request/response model class diagram](images/request-response.png)

### 4.1.2 Pipeline Orchestration

The `/retrieve-references` endpoint orchestrates the full pipeline:

1. **Text Analysis** — Calls `analyze_text()` from the NLP API (via `asyncio.to_thread`) to segment and classify sentences.
2. **Claim Filtering** — Separates identified claims from non-claims based on the `is_claim` flag in each sentence record.
3. **Evidence Retrieval** — Passes the list of claim strings to `retrieval.retrieve_references()` (async).
4. **Scoring** — For each claim, calls `scoring.check_claim()` with the retrieved evidence.
5. **Response Assembly** — Combines all results into a unified `RetrievalResponse`, preserving the original sentence order.

Non-claim sentences are included in the response with `is_claim=False`, `verdict="Not Applicable"`, `truth_score=0.0`, and a fixed reasoning string of `"Not a factual claim."`.

### 4.1.3 CORS Configuration

Cross-Origin Resource Sharing (CORS) is configured to accept all origins (`allow_origins=["*"]`) to facilitate development and deployment on platforms like HuggingFace Spaces where the frontend and backend may be served from different origins.

### 4.1.4 Model Warmup

At application startup, the `startup_event` handler invokes `analyze_text()` on a dummy string to trigger lazy loading of all NLP models (spaCy, BART, KeyBERT). This ensures the first real request does not incur a multi-second model loading delay.

---

## 4.2 Information Extraction Service

The Information Extraction service is responsible for understanding natural language text. It is composed of four modules, orchestrated by an NLP pipeline.

### 4.2.1 Component Class Diagram

![Class diagram for the NLPPipeline and its collaborators](images/component-class-diagram.png)

### 4.2.2 Claim Detection (`claim_detection.py`)

**Model**: `facebook/bart-large-mnli` (Hugging Face zero-shot classification pipeline).

**Algorithm (pseudo-code)**:

```text
FUNCTION is_claim(sentence):
    result ← zero_shot_classify(sentence, labels=["factual claim", "opinion/comment"])
    score  ← result.scores["factual claim"]

    // Apply opinion-cue penalty
    IF sentence contains any OPINION_CUE (e.g. "I think", "probably", "should"):
        score ← score × 0.4

    // Apply question penalty
    IF sentence contains "?":
        score ← score × 0.6

    RETURN (score ≥ 0.40, score)
```

**Opinion Cues**: A predefined list of phrases (`"i think"`, `"i believe"`, `"in my opinion"`, `"i feel"`, `"seems"`, `"probably"`, `"maybe"`, `"should"`, `"beautiful"`, `"awesome"`, `"amazing"`, `"love"`, `"hate"`, `"wonderful"`) that trigger the 0.4× penalty multiplier. This heuristic significantly reduces false positives on subjective statements.

**Threshold**: A clause is classified as a claim if its adjusted factual score is `≥ 0.40`.

### 4.2.3 Entity Extraction (`entity_extraction.py`)

**Model**: `en_core_web_trf` (spaCy transformer-based NER model).

Extracts named entities from sentences and returns them as `(text, label)` tuples. Supported entity types include `PERSON`, `ORG`, `GPE` (geopolitical entity), `DATE`, `MONEY`, `NORP` (nationality / religious / political group), and other labels defined by the spaCy NER model.

### 4.2.4 Keyword Extraction (`keyword_extraction.py`)

**Model**: KeyBERT (BERT-based keyword extraction).

Extracts the top-N most relevant keywords from a sentence using cosine similarity between the document embedding and candidate n-gram embeddings. Default `top_n` is 5 for `analyze_sentence` and 10 for `analyze_text`.

### 4.2.5 Unified API (`api/nlp_api.py`)

The `nlp_api.py` module provides a simplified public interface for external consumers and uses the **Singleton pattern** to ensure the NLP pipeline (and its heavyweight models) is loaded only once per process.

**Key functions**:

| Function | Description |
|---|---|
| `analyze_text(text, ...)` | Full text analysis: segments text into sentences/clauses, then runs claim detection, entity extraction, and keyword extraction on each. Returns a structured dictionary with a `success` flag, the per-clause results, and aggregate statistics. |
| `analyze_sentence(sentence, ...)` | Analyses a single sentence (no segmentation). |
| `split_into_clauses(text)` | Heuristic clause splitter used internally by `analyze_text`. |

**Clause splitting**: Before per-clause analysis, compound sentences are split at the conjunctions `and` / `but` (case-insensitive) using a regular expression. Adjacent fragments shorter than five words are merged with the previous clause to avoid fragmenting short coordinated structures.

---

## 4.3 Evidence Retrieval Service

### 4.3.1 Retrieval (`retrieval.py`)

The retrieval module uses the **Tavily Search API** to find web-based evidence for each claim and computes a composite weight for ranking.

**Algorithm (pseudo-code)**:

```text
FUNCTION retrieve_references(claims):
    FOR EACH claim IN claims:
        results ← tavily.search(claim, max_results=5, depth="advanced")

        FOR EACH result IN results:
            snippet         ← truncate(result.content, 600 chars at last "." after pos 300)
            domain_score    ← calculate_evidence_weight(result.url, result.title)
            semantic_score  ← calculate_semantic_relevance(claim, snippet)
            weight          ← (domain_score × 0.6) + (semantic_score × 0.4)

            IF semantic_score < 0.3:
                weight ← weight × 0.7    // Penalise off-topic evidence

            references.append({title, url, snippet, weight, semantic_score, domain_score})

        Sort references by weight (descending)
        Apply enforce_source_diversity(references, max_per_domain=2)

    RETURN claim → references mapping
```

### 4.3.2 Domain Credibility Scoring

Sources are categorised into authority tiers. Unknown domains receive a default mid-credibility score so that they neither dominate nor are excluded from the ranking.

| Tier | Score Range | Examples |
|---|---|---|
| High Credibility | 0.95 – 1.00 | `.gov`, `.edu`, `reuters.com`, `apnews.com`, `bbc.com`, `bbc.co.uk`, `nature.com`, `science.org`, `sciencedirect.com`, `nih.gov`, `cdc.gov`, `who.int`, `nytimes.com`, `washingtonpost.com`, `wsj.com`, `economist.com`, `ft.com` |
| Medium Credibility | 0.80 – 0.90 | `wikipedia.org`, `britannica.com`, `theguardian.com`, `cnbc.com`, `bloomberg.com`, `nationalgeographic.com`, `scientificamerican.com`, generic `.org` (0.80) |
| Low Credibility | 0.30 | `reddit.com`, `quora.com`, `answers.com`, `wordpress.com`, `blogspot.com`, `medium.com`, generic blog/forum URLs |
| Default | 0.60 | Unknown domains |

### 4.3.3 Semantic Relevance Scoring

Uses the `all-MiniLM-L6-v2` sentence-transformer model to compute cosine similarity between the claim and the evidence snippet (truncated to the first 512 characters before encoding). Returns a value in `[0.0, 1.0]`. If the model fails to load or produces a zero-norm embedding, the function falls back to a neutral default of `0.75`.

### 4.3.4 Source Diversity Enforcement

`enforce_source_diversity()` walks the weight-sorted reference list and limits each unique domain (with the leading `www.` stripped) to a maximum of two entries. Because the input list is already sorted by weight, this preserves the highest-quality entries from each domain while preventing any single source from monopolising the evidence set.

---

## 4.4 Scoring Service (`scoring.py`)

The scoring module implements a **hybrid scoring** approach: the LLM provides a qualitative verdict and a quantitative truth score, which are then adjusted by system-calculated quality factors based on the evidence set.

### 4.4.1 Scoring Algorithm (pseudo-code)

```text
FUNCTION check_claim(claim, references):
    IF references IS EMPTY:
        RETURN {truth_score: 0.0, verdict: "No Evidence", reasoning: "..."}

    // Step 1: Evidence reliability analysis
    reliability ← analyze_evidence_reliability(references, claim)
    avg_weight  ← AVERAGE(ref.weight FOR ref IN references)

    // Step 2: Build evidence context (top 5 references with quality labels)
    evidence_text ← format("Evidence i [Quality: weight] (title): snippet[:400]" for i, ref in references[:5])

    // Step 3: LLM analysis (Groq primary, Ollama fallback)
    llm_response ← groq_analyze(prompt, system_message)
    Parse VERDICT, TRUTH_SCORE, REASONING from llm_response

    // Step 4: Post-processing adjustment
    quality_factor ← 0.7 + (0.3 × avg_weight)
    IF |references| < 3:
        quality_factor ← MAX(quality_factor, 0.85)

    final_score ← llm_score × quality_factor × reliability.multiplier
    final_score ← CLAMP(final_score, 0.0, 1.0)

    RETURN {truth_score, llm_score, quality_factor, verdict, reasoning}
```

### 4.4.2 Evidence Reliability Analysis

`analyze_evidence_reliability()` counts the number of unique domains contributing high-quality evidence (`domain_score ≥ 0.85`) and maps that count to a multiplier that softly penalises analyses backed by only one or two strong sources.

| Unique High-Quality Sources (`domain_score ≥ 0.85`) | Multiplier |
|---|---|
| ≥ 4 | 1.00 |
| 3 | 0.97 |
| 2 | 0.95 |
| 1 | 0.90 |
| 0 | 0.85 |

### 4.4.3 LLM Integration

The system supports two LLM backends.

1. **Groq API (primary)** — Calls the `llama-3.3-70b-versatile` model via the Groq cloud API. Requires the `GROQ_API_KEY` environment variable. Temperature is fixed at `0.1` and `max_tokens` is `300`.
2. **Local Ollama (fallback)** — Calls `llama3.1:8b` via a local Ollama server at `http://localhost:11434/api/chat`. No API key required; expects `ollama serve` to be running and the model to have been pulled.

The LLM is prompted with a strict, parser-friendly output format:

```text
VERDICT: [True|False|Uncertain]
TRUTH_SCORE: [0.00 to 1.00]
REASONING: [Brief explanation...]
```

The scorer parses these three lines, clamps `TRUTH_SCORE` to `[0.0, 1.0]`, and applies the post-processing multipliers described above before returning. On any LLM error, the function returns a `verdict="Error"` record so the caller can surface the failure inline rather than crashing the request.

---

## 4.5 Web Scraper Service

The Web Scraper service provides targeted content extraction from web pages. It is designed around a **Strategy pattern** in which different `SiteRule` objects encapsulate the extraction strategy for different families of websites.

### 4.5.1 Scraping Pipeline

![Scraping pipeline from URL input to ParsedContent](images/scraper-process.png)

`scrape_url` is the async public entry point and is implemented by wrapping the synchronous `_scrape` in `asyncio.to_thread`, keeping the FastAPI event loop responsive.

### 4.5.2 Site Rules

Pre-configured extraction rules currently exist for 12 site families, plus a generic fallback rule.

| Rule Name | Domains |
|---|---|
| Wikipedia | `wikipedia.org`, `en.wikipedia.org`, `zh.wikipedia.org` |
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
| Fallback (generic) | matches when no rule above applies |

### 4.5.3 Anti-Crawl Module (`anti_crawl.py`)

Implements the following countermeasures, bundled into a single `requests.Session` produced by `create_session()`.

| Feature | Implementation |
|---|---|
| User-Agent Rotation | Pool of 10 desktop + 3 mobile User-Agent strings, randomly selected per request via `get_random_user_agent`. |
| Realistic Headers | Full browser-like HTTP headers, including `Accept`, `Accept-Language` (rotated), `Sec-Fetch-*`, and a randomised `Referer`. |
| Random Delays | Random sleep of approximately 0.5–2.0 seconds between requests when `delay=True`. |
| Retry with Backoff | Up to 3 retries with `0.5×` exponential backoff for status codes `429`, `500`, `502`, `503`, `504`, configured via `urllib3.util.retry.Retry`. |
| Proxy Support | Optional HTTP/HTTPS proxy passed through to the session. |
| Encoding Detection | Falls back to `response.apparent_encoding` when the server reports `ISO-8859-1`. |

### 4.5.4 HTML Parser (`parser.py`)

The parser applies extraction strategies in order of preference:

1. **CSS selectors via BeautifulSoup** — primary method, driven by `SiteRule.title_css`, `content_css`, `author_css`, and `date_css`.
2. **XPath via lxml (optional)** — used as a fallback when CSS selectors yield no content and the rule defines an XPath.
3. **Generic Fallback rule** — applied when site-specific rules find no content.

Before extraction, all selectors in `SiteRule.remove_css` are stripped from the document to remove navigation, footer, advertisement, and sidebar noise. Whitespace is normalised in the joined paragraph text.

### 4.5.5 Data Model

![ParsedContent dataclass returned by the web scraper](images/data-model.png)