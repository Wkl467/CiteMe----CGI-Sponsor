# 2. Terminology

The following terms are used throughout the codebase and this manual. Familiarity with these definitions is recommended before reading subsequent sections.

**Claim** — A sentence or clause identified as a verifiable factual statement, as opposed to an opinion or subjective remark. Claim detection is handled by a zero-shot classification model.

**Non-claim** — A segment of the input that is classified as opinion, commentary, or otherwise unverifiable. These segments are passed through the pipeline without scoring.

**Truth Score** — A numerical value between 0.0 and 1.0 produced by the scoring module, representing the assessed credibility of a claim. Displayed in the frontend as a 0–100% figure.

**Verdict** — The categorical output of the scoring module for each claim: one of `True`, `False`, or `Uncertain`.

**Grade** — A letter grade (A through F) derived from the truth score. Thresholds: A (90–100), B (80–89), C (70–79), D (60–69), F (0–59).

**Evidence / Reference** — A web-sourced snippet and its associated URL retrieved to support or contradict a given claim.

**Domain Score** — A credibility rating assigned to a source based on the reputation of its domain. Domains are placed in predefined authority tiers (e.g. academic journals score higher than unknown blogs).

**Semantic Score** — A relevance metric (0–1) measuring how closely a piece of retrieved evidence relates to a given claim, computed using cosine similarity between sentence embeddings.

**Weight** — A combined quality score assigned to each piece of evidence, calculated as a 60/40 blend of domain score and semantic score respectively.

**Quality Factor** — A post-processing multiplier applied to the LLM truth score, derived from the average evidence weight across the retained references for a claim.

**Reliability Multiplier** — A second post-processing multiplier derived from the count of unique high-quality sources (domain score ≥ 0.85) supporting a claim.

**Zero-Shot Classification** — A machine learning technique in which a model classifies text into categories without having been trained on labelled examples of those categories. CiteMe uses `facebook/bart-large-mnli` for this purpose to distinguish factual claims from opinions.

**Sentence Embeddings** — Dense vector representations of text produced by the `sentence-transformers/all-MiniLM-L6-v2` model, used for computing semantic similarity between claims and evidence.

**Cosine Similarity** — A vector similarity metric (0–1) used to measure the relevance between the embedding of a claim and the embedding of a retrieved evidence snippet.

**Clause Splitting** — A heuristic preprocessing step that splits compound sentences at conjunctions (`and`, `but`) into independent clauses for finer-grained claim analysis. Clauses shorter than five words are merged with neighbouring fragments to avoid over-fragmentation.

**SiteRule** — A dataclass that bundles CSS selectors, optional XPath expressions, and removal rules describing how to extract structured content (title, body, author, date) from a specific website.

**Fallback Rule** — A generic `SiteRule` used by the web scraper when no domain-specific rule matches the target URL.

**Anti-Crawl** — The set of countermeasures (rotating User-Agents, randomised delays, retry with backoff, optional proxy support) used by the scraper to mitigate being blocked by target websites.

**CORS** — Cross-Origin Resource Sharing. A browser security policy; the backend enables CORS middleware to allow the frontend to communicate with the API across different origins.

**Share Code** — A unique identifier generated when a user shares their analysis results. Used as the URL path for the shared result page (`/share/[share_code]`) and as a unique key in the `results_sharing` table.

**Owner UID** — A randomly generated identifier persisted in the browser's `localStorage` to associate a result with the user who created it. Used to authorise privacy-setting changes on a shared result.

**RID (Result ID)** — A unique identifier generated client-side (timestamp + random component) used both as the dynamic route segment (`/result/[rid]`) and as the share code when the result is persisted to Supabase.

**NLP Pipeline** — The singleton object that orchestrates sentence segmentation (spaCy), claim detection (BART-MNLI), entity extraction (spaCy NER), and keyword extraction (KeyBERT). Loaded once at backend startup and reused across requests.
