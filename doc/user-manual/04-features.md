# 4. Features and Functionality

## 4.1 Text Input Modes

Cite Me supports two methods of submitting content for analysis:

### 4.1.1 Direct Text Input

Simply type or paste any block of text into the input area. The box will automatically expand to accommodate your content. There is no strict character limit, but for best performance we recommend submitting passages of up to approximately 2,000 words. Very long texts may take longer to process.

### 4.1.2 URL Input (Web Article Scraping)

If you wish to verify an online article or web page, you can paste the full URL (beginning with `http://` or `https://`) directly into the input box. The input box will switch to a compact single-line mode to indicate it has detected a URL.

When you submit a URL:

- The system sends the URL to our web scraping service
- The article's main text content is automatically extracted
- The extracted text is placed into the input box for your review
- You may then submit the extracted text for full credibility analysis

::: warning
URL scraping works best with publicly accessible articles on major news websites, Wikipedia, academic sources, and similar platforms. Pages behind paywalls, login walls, or websites that actively block automated access may not work correctly. In these cases, please copy and paste the article text directly.
:::

Supported sites include (but are not limited to): Wikipedia, BBC News, CNN, Reuters, The Guardian, The New York Times, AP News, The Washington Post, ArXiv, GitHub, and Stack Overflow.

## 4.2 The Analysis Pipeline

When you submit text for analysis, Cite Me processes it through a sophisticated multi-stage pipeline:

### Stage 1: Sentence Segmentation and Claim Detection

- The text is broken down into individual sentences and clauses.
- Each sentence is evaluated by an AI classifier (using the `facebook/bart-large-mnli` zero-shot model) to determine whether it contains a verifiable factual claim.
- Sentences that are identified as opinions, questions, or subjective statements are noted but not scored for credibility.
- Compound sentences joined by 'and' or 'but' are intelligently split into sub-clauses for more precise analysis.

### Stage 2: Evidence Retrieval

- For each identified claim, the system searches the internet using the Tavily Search API with advanced search depth.
- Up to 5 relevant sources are retrieved per claim.
- Each source is evaluated for domain credibility (e.g., `.gov` and `.edu` domains score higher than personal blogs).
- Semantic relevance between the claim and the retrieved evidence is calculated using sentence embeddings.
- Source diversity is enforced to avoid over-reliance on a single website.

### Stage 3: AI-Powered Scoring

- Each claim and its retrieved evidence are passed to a Large Language Model (LLM).
- The LLM evaluates the evidence and provides: a verdict (True, False, or Uncertain), a raw truth score between 0.00 and 1.00, and a plain-language reasoning explanation.
- The raw score is then adjusted based on: evidence quality (source credibility), number of independent high-quality sources, and evidence diversity.
- The final score is converted to a 0–100 percentage for display.

## 4.3 Understanding the Credibility Analysis Report

Once analysis is complete, you will be taken to a results page containing several key sections:

### 4.3.1 Overall Credibility Score

At the top of the report, a circular progress ring displays your overall credibility score (0–100) and letter grade. This is calculated as the weighted average of all individual claim scores within your submitted text.

The score is colour-coded:

| Grade | Score | Label | Meaning |
| --- | --- | --- | --- |
| A | 90–100 | Highly Credible | The claim is well-supported by multiple authoritative sources. |
| B | 80–89 | Mostly Credible | The claim is supported by good evidence with minor uncertainty. |
| C | 70–79 | Somewhat Credible | Evidence is present but mixed or inconclusive. |
| D | 60–69 | Questionable | Limited or weak supporting evidence; treat with caution. |
| F | 0–59 | Low Credibility | The claim is not supported or contradicted by available evidence. |

### 4.3.2 Score Distribution Chart

Below the overall score, a bar chart shows how your text's assertions are distributed across the five grade categories (A through F). This gives you a quick visual summary of whether the text is generally credible, mixed, or consistently low-quality.

### 4.3.3 Text Analysis View

The original text is displayed with all identified claims highlighted in colour. Each highlighted claim:

- Is underlined and colour-coded according to its credibility score
- Displays a superscript number showing its exact score
- Shows a tooltip when you hover over it, giving a brief summary of the confidence level and evidence
- Can be clicked to scroll the page to the detailed analysis card for that specific claim

::: tip
Hover over any highlighted claim to see a quick preview. Click on it to jump directly to the full evidence and reasoning for that claim in the Detailed Assertion Analysis section below.
:::

### 4.3.4 Detailed Assertion Analysis

For every identified claim, a dedicated card shows:

- The exact text of the claim (shown in quotation marks)
- The credibility score and letter grade for that specific claim
- An **Explanation** — a plain-language summary of the AI's reasoning
- **Evidence** — a snippet from the most relevant retrieved source
- **Sources** — a list of all sources consulted, with titles and URLs

## 4.4 Non-Claim Sentences

Not all sentences in your submitted text will be analysed for credibility. Sentences classified as opinions, questions, or subjective comments will not receive a score. These are included in the text display without highlighting. This is intentional behaviour — Cite Me is designed to evaluate verifiable facts, not personal opinions or predictions.

Examples of sentences that will **NOT** be scored:

- "I think this policy is unfair." — subjective opinion
- "Is climate change real?" — a question
- "This is the most beautiful city in the world." — subjective evaluation
- "Maybe things will improve next year." — prediction or speculation

## 4.5 Session Caching

Your analysis results are temporarily stored in your browser session. This means:

- Refreshing the results page will re-display your results without re-running the analysis
- Results are not stored permanently and will be lost when you close the browser tab or window
- Each new analysis generates a unique Result ID, visible at the top of the report page
- You can navigate back to the homepage and return to a result page using the browser's back button, as long as the session is still active