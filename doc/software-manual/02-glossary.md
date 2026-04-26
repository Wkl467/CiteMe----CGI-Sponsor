# 2. Glossary of Terms

This section defines project-specific terminology and jargon used throughout the software manual and in the codebase.

| Term | Definition |
|---|---|
| **Claim** | A factual assertion within a body of text that can be objectively verified as true or false. Distinguished from opinions, questions, and subjective statements. |
| **Claim Detection** | The NLP process that classifies a sentence (or clause) as either a *factual claim* or a *non-claim* (opinion/comment) using zero-shot classification. |
| **Clause Splitting** | A heuristic preprocessing step that splits compound sentences at conjunctions ("and", "but") into independent clauses for finer-grained claim analysis. |
| **Truth Score** | A floating-point value in the range [0.0, 1.0] representing the assessed truthfulness of a claim. Values near 1.0 indicate high confidence that the claim is true; values near 0.0 indicate it is false. |
| **Verdict** | A categorical label assigned by the LLM to a claim: `True`, `False`, or `Uncertain`. |
| **Evidence** | A text snippet retrieved from the web that is relevant to a given claim and used as input for credibility scoring. |
| **Domain Score** | A weight in [0.0, 1.0] reflecting the editorial credibility of a source's domain (e.g., `.gov` and `.edu` domains score higher than blog platforms). |
| **Semantic Score** | A cosine similarity value in [0.0, 1.0] measuring how semantically related an evidence snippet is to the original claim, computed using sentence embeddings. |
| **Evidence Weight** | A composite score combining domain score (60%) and semantic score (40%) that ranks the overall quality and relevance of a piece of evidence. |
| **Source Diversity** | The enforcement of a maximum number of references per domain to prevent over-reliance on a single source during evidence retrieval. |
| **Quality Factor** | A post-processing multiplier derived from the average evidence weight that adjusts the LLM truth score to reflect the underlying evidence quality. |
| **Reliability Multiplier** | A multiplier based on the number of unique high-quality sources that agreed on the verdict, used in the final truth score calculation. |
| **SiteRule** | A data structure containing CSS selectors and optional XPath expressions that define how to extract structured content (title, body, author, date) from a specific website. |
| **Fallback Rule** | A generic extraction rule applied when no site-specific SiteRule matches the target URL. |
| **Anti-Crawl** | The set of countermeasures (rotating User-Agents, random delays, retry logic) used to prevent the web scraper from being blocked by target websites. |
| **Grading System** | The frontend's letter-grade mapping that converts a numeric credibility score (0–100) into a letter grade (A–F) with corresponding colour coding. |
| **NLP Pipeline** | The singleton object that orchestrates sentence segmentation (spaCy), claim detection (BART-MNLI), entity extraction (spaCy NER), and keyword extraction (KeyBERT). |
| **Tavily** | A third-party search API used for evidence retrieval. It provides web search results with content snippets. |
| **Groq** | A cloud inference provider used to run the LLaMA 3.3 70B model for LLM-based claim analysis. |
| **Ollama** | A local LLM inference server that can serve models such as LLaMA 3.1 8B for offline claim analysis. |
| **spaCy** | An open-source NLP library used for sentence segmentation and named entity recognition. The project uses the `en_core_web_trf` transformer-based model. |
| **KeyBERT** | A keyword extraction library that uses BERT-based embeddings to identify the most relevant keywords in a sentence. |
| **Zero-Shot Classification** | A classification paradigm where the model can classify text into categories it has not been explicitly trained on, using natural language descriptions of the categories. The project uses the `facebook/bart-large-mnli` model for this purpose. |
| **FastAPI** | A modern, high-performance Python web framework used to build the backend REST API. |
| **Next.js** | A React-based framework for building server-rendered and statically exported web applications. Used for the frontend. |
| **RID (Result ID)** | A unique identifier generated on the frontend (timestamp + random string) to track and cache analysis results per session. |
