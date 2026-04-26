# 6. Data Flow and Processing

## 6.1 End-to-End Data Flow Diagram

The following diagram traces a single user request from input text to rendered results:

```
                              ┌───────────┐
                              │ User Input│
                              │  (text)   │
                              └─────┬─────┘
                                    │
                                    ▼
                        ┌───────────────────────┐
                        │  Frontend (page.tsx)   │
                        │  Store text in         │
                        │  sessionStorage        │
                        │  Navigate to /result   │
                        └───────────┬───────────┘
                                    │
                  POST /retrieve-references {text}
                                    │
                                    ▼
         ┌──────────────────────────────────────────────┐
         │                   main.py                     │
         │          Orchestration Layer                   │
         └─────────────────────┬────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   analyze_text()     │
                    │   (NLP Pipeline)     │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────────────────┐
                    │  For each sentence/clause:       │
                    │  ┌────────────────────────────┐  │
                    │  │ 1. Claim Detection          │  │
                    │  │    (BART-MNLI zero-shot)    │  │
                    │  │ 2. Entity Extraction         │  │
                    │  │    (spaCy NER)              │  │
                    │  │ 3. Keyword Extraction        │  │
                    │  │    (KeyBERT)                │  │
                    │  └────────────────────────────┘  │
                    └──────────┬──────────────────────┘
                               │
                     Output: List of {text, is_claim,
                             claim_score, entities, keywords}
                               │
                    ┌──────────▼──────────┐
                    │ Filter: is_claim     │
                    │ == True claims only  │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────────────────┐
                    │  retrieve_references(claims)     │
                    │                                  │
                    │  For each claim:                  │
                    │  ┌────────────────────────────┐  │
                    │  │ 1. Tavily API search        │  │
                    │  │ 2. Domain score calculation  │  │
                    │  │ 3. Semantic relevance calc   │  │
                    │  │ 4. Composite weight calc     │  │
                    │  │ 5. Sort by weight            │  │
                    │  │ 6. Source diversity filter    │  │
                    │  └────────────────────────────┘  │
                    └──────────┬──────────────────────┘
                               │
                     Output: claim → List[Reference]
                               │
                    ┌──────────▼──────────────────────┐
                    │  check_claim(claim, refs)        │
                    │                                  │
                    │  For each claim:                  │
                    │  ┌────────────────────────────┐  │
                    │  │ 1. Evidence reliability      │  │
                    │  │    analysis                  │  │
                    │  │ 2. Build LLM prompt          │  │
                    │  │ 3. LLM inference (Groq)     │  │
                    │  │ 4. Parse verdict + score     │  │
                    │  │ 5. Quality factor adjustment │  │
                    │  │ 6. Reliability multiplier    │  │
                    │  └────────────────────────────┘  │
                    └──────────┬──────────────────────┘
                               │
                     Output: {verdict, truth_score, reasoning}
                               │
                    ┌──────────▼──────────┐
                    │  Assemble Response   │
                    │  (JSON)              │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼───────────────────────┐
                    │  Frontend (ResultClient.tsx)       │
                    │  ┌────────────────────────────┐   │
                    │  │ 1. Convert API response      │   │
                    │  │ 2. Map claims to text segs   │   │
                    │  │ 3. Calculate overall score   │   │
                    │  │ 4. Render inline highlights  │   │
                    │  │ 5. Render detail cards       │   │
                    │  │ 6. Cache in sessionStorage   │   │
                    │  └────────────────────────────┘   │
                    └──────────────────────────────────┘
```

## 6.2 Data Transformation Summary

| Stage | Input | Output | Key Transformation |
|---|---|---|---|
| Text Input | Raw user text (string) | — | Stored in `sessionStorage` |
| NLP Analysis | Text string | `{sentences: [{text, is_claim, claim_score, entities, keywords}]}` | Sentence segmentation + clause splitting + per-clause NLP analysis |
| Claim Filtering | NLP analysis result | List of claim strings | Keep only sentences where `is_claim=true` |
| Evidence Retrieval | List of claim strings | `{claim: [Reference]}` | Web search + scoring + diversity filtering |
| Scoring | Claim + evidence list | `{verdict, truth_score, reasoning}` | LLM analysis + post-processing |
| Response Assembly | All intermediate results | `RetrievalResponse` JSON | Merge claims and non-claims into ordered response |
| Frontend Conversion | API JSON response | `ResultData` | Filter valid claims, scale scores ×100, create text segments |

## 6.3 Score Calculation Pipeline

The final truth score undergoes three layers of adjustment:

```
LLM Raw Score (0.0–1.0)
      │
      ├──× Quality Factor = 0.7 + (0.3 × avg_evidence_weight)
      │   (Min 0.85 if < 3 references)
      │
      ├──× Reliability Multiplier (0.85–1.0)
      │   (Based on #unique high-quality sources)
      │
      └──→ Final Truth Score (clamped to [0.0, 1.0])
              │
              ├──× 100 → Confidence Score (0–100)
              │
              └──→ Letter Grade (A–F) via grading system
```
