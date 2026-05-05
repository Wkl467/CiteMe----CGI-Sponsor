# 3. Getting Started

## 3.1 Accessing Cite Me

Cite Me requires no account registration or login. To access the platform:

1. Open your web browser.
2. Navigate to the Cite Me web address provided by your institution or the project team.
3. The homepage will load immediately, presenting the main input area.

::: info
If the backend services are starting up for the first time, the system may take up to 30 seconds to be ready. A brief delay on your first request is normal. Subsequent requests will be faster.
:::

## 3.2 The Homepage

When you first visit Cite Me, you will see:

- The Cite Me logo and title at the top, styled in green
- A short description explaining the purpose of the tool
- A large text input area in the centre of the page with a placeholder prompt
- A green submit button (arrow icon) in the bottom-right corner of the input area
- A navigation bar at the top of the page
- Informational sections below the input area describing features and testimonials

## 3.3 Your First Analysis — Step by Step

Follow these steps to perform your first credibility analysis:

1. Locate the text input box on the homepage.
2. Type or paste the text you wish to verify into the input box. The box will expand automatically as you add more text.
3. Once you are satisfied with the text, click the green circular arrow button on the right side of the input box.
4. The system will navigate you to a results page and display a loading spinner while it processes your text. This typically takes 10–30 seconds depending on text length and complexity.
5. When processing is complete, your Credibility Analysis Report will appear.

::: warning
Do not close the browser tab or navigate away while the loading spinner is visible. Doing so will cancel the analysis. The results are temporarily cached in your browser session; refreshing the page after results load will preserve them.
:::

## 3.4 Visual Walkthrough

The following walkthrough provides a step-by-step visual guide to using Cite Me. Each screenshot illustrates a key stage of the user journey, from arriving at the homepage to interpreting a complete Credibility Analysis Report. New users are encouraged to follow along with these images during their first session.

### Step 1: The Homepage

When you first arrive at Cite Me, you will be greeted by the homepage. The central element is the large input box labelled with placeholder text reading "Paste any text, article, or a URL directly to verify its accuracy and get credibility scores...". The green circular button on the right-hand side of this box is the submit button.

![The Cite Me homepage in its initial state](./images/homepage-empty.jpeg)

*Figure 1: The Cite Me homepage in its initial state, showing the empty input box with placeholder text and the green submit button on the right.*

Key elements visible on the homepage include:

- The Cite Me logo in the top-left, with a small score indicator [100] indicating perfect credibility.
- The navigation bar across the top of the page.
- The page heading "Cite Me" in large green text with a tagline beneath it explaining the product purpose.
- The main input box, which expands automatically as you type.
- The green circular submit button (with an arrow icon) for submitting your text.

### Step 2: Entering Text for Analysis

Type or paste any text or URL directly into the input box. The placeholder text will disappear as soon as you begin typing. As shown in Figure 2, the user has entered a short factual claim: "Argentina won the 2022 FIFA World Cup". You may submit a short claim like this, a paragraph from an article, an entire essay, or a URL to a web page.

![The homepage with a sample claim entered](./images/homepage-with-text.jpeg)

*Figure 2: The homepage after a user has entered a sample claim. The submit button on the right remains visible and is ready to be clicked.*

Once you are satisfied with the text in the input box, click the green submit button. The system will display a brief loading screen while it processes your text, and you will then be automatically taken to the results page.

::: tip
If you paste a URL beginning with `http://` or `https://`, the input box will automatically switch to a single-line URL mode. The submit button changes to a link icon. Click submit to fetch and extract the article content first, then click submit again to analyse the extracted text.
:::

### Step 3: A High-Credibility Result

The Credibility Analysis Report generated for the claim "Argentina won the 2022 FIFA World Cup" is shown in Figure 3. This is a verifiable, well-documented fact, and the system has correctly assigned it a Grade B score of 83/100.

![A high-credibility result page](./images/result-high-credibility.jpeg)

*Figure 3: A complete results page for a true factual claim. The overall score is 83 (Grade B), and the Assertion Score Distribution shows 100% of assertions falling in the Grade B range.*

Note the key sections visible on this report:

- **Overall Credibility Score** (top right): A blue circular ring displays 83 with the letter grade B beneath.
- **Assertion Score Distribution**: A bar chart confirming that 1 out of 1 assertion received a Grade B.
- **Text Analysis**: The original claim is shown with blue underlined text and a small superscript score "[83]" to indicate its credibility rating.
- **Confidence Score Legend**: The colour code key for grades A through F.
- **Detailed Assertion Analysis**: A card showing the claim, its score, an Explanation written by the AI, an Evidence snippet from the most relevant retrieved source, and a list of all Sources consulted.

### Step 4: A Low-Credibility Result — Detecting a False Claim

The Credibility Analysis Report for the claim "Barack Obama is currently the US president" is shown in Figure 4. This is a false statement — Obama's presidency ended in January 2017. The system has correctly identified this as a low-credibility claim and assigned it a Grade F score of 0/100.

![A low-credibility result page](./images/result-low-credibility.jpeg)

*Figure 4: The same report layout for a false factual claim. The overall score is 0 (Grade F), and the bar chart shows 100% of assertions in the Grade F range.*

Several features of this result are worth highlighting:

- The overall score ring is now coloured red instead of blue, providing an immediate visual signal of low credibility.
- The claim text in the Text Analysis section is displayed in red with a superscript "[0]", making the false claim immediately obvious.
- The Explanation card provides a clear, plain-language reasoning: it explicitly states that Obama's presidency ended in January 2017 and references retrieved evidence mentioning the current president.
- The Evidence snippet quotes a passage describing Obama's historical career.
- The Sources list links to authoritative sources including obamalibrary.gov, the White House archives, and govtrack.us.

### What This Demonstrates

These two examples illustrate how Cite Me can quickly distinguish between true and false factual claims. In both cases the user submitted a single sentence, the system retrieved relevant authoritative sources, and the AI produced a transparent, evidence-backed score along with a written explanation of its reasoning.

In typical use, you will likely submit longer texts containing multiple claims. The Credibility Analysis Report scales accordingly: each claim is highlighted independently in the Text Analysis view, the bar chart visualises the distribution across grades, and a separate Detailed Assertion Analysis card is generated for every claim identified.

::: info
For a comprehensive description of every element of the results page, see the [Features and Functionality](./04-features) page.
:::