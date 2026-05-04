# 6. Data Flow and Processing

This chapter complements the architectural overview in [Chapter 3](./03-architecture.md) with detailed data-flow and sequence diagrams.

## 6.1 End-to-End Data Flow Diagram

The following diagram traces a single user request from input text to rendered results.

![End-to-end data flow for a single analysis request](images/e2e-data-flow.png)

## 6.2 URL Input Variant

When the user submits a URL instead of free-form text, the frontend (or a backend client) first calls `POST /crawler` with `{url}`. The endpoint runs `scrape_url_sync` in a thread, returning a `ScrapeResponse` whose `content` field contains the cleaned plain-text body of the article. That text is then submitted to `POST /retrieve-references` as if the user had pasted it directly, so the rest of the pipeline is identical.

## 6.3 Share and View-Shared-Result Flow

The full sequence diagram below covers the analysis pipeline, the share flow, and the view-shared-result flow as one continuous interaction. See [§3.5.3](./03-architecture.md#353-sequence-diagram) for the canonical sequenceDiagram source; the share-only sub-flow is repeated here for reference.

![Sequence diagram for share creation and protected viewing](images/share-sequence.png)

## 6.4 Data Transformation Summary

| Stage | Input | Output | Key Transformation |
|---|---|---|---|
| Text Input | Raw user text (string) | — | Stored in `sessionStorage` |
| URL Input (optional) | URL string | Plain-text article body | `scrape_url` → `ParsedContent.content` |
| NLP Analysis | Text string | `{sentences: [{text, is_claim, claim_score, entities, keywords}]}` | Sentence segmentation + clause splitting + per-clause NLP analysis |
| Claim Filtering | NLP analysis result | List of claim strings | Keep only sentences where `is_claim=true` |
| Evidence Retrieval | List of claim strings | `{claim: [Reference]}` | Web search + scoring + diversity filtering |
| Scoring | Claim + evidence list | `{verdict, truth_score, reasoning}` | LLM analysis + post-processing |
| Response Assembly | All intermediate results | `RetrievalResponse` JSON | Merge claims and non-claims into ordered response |
| Frontend Conversion | API JSON response | `ResultData` | Filter valid claims, scale scores ×100, create text segments |
| Share Persistence | `ResultData` + `owner_uid` | Row in `results_sharing` | `upsert` with `share_code` as conflict target |
| Share Verification | `share_code` + password | 200 / 401 | Compare `sha256(password)` against `password_hash` |

## 6.5 Score Calculation Pipeline

The final truth score undergoes three layers of adjustment.

![Score calculation pipeline (LLM score → quality factor → reliability multiplier → final score)](images/score-calc.png)