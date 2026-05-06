# 7. Data Collection and Privacy

## 7.1 What Data Is Collected

Cite Me is designed with user privacy as a priority. The following data handling practices apply:

- Text submitted for analysis is sent to our backend servers for processing. It is used solely to generate your credibility report and is stored permanently in our Supabase database.
- URL submissions are processed by our web scraping service, which retrieves public web page content. Only publicly accessible content is fetched.
- No personal account data is required or collected. There is no registration, login, or user profiling.
- Session data (your analysis results) is stored temporarily in your browser's `sessionStorage` and is automatically cleared when you close the browser tab.

## 7.2 Third-Party Services

Cite Me relies on the following third-party services to deliver its functionality:

- **Tavily Search API** — used to retrieve evidence from the internet. Submitted claims are sent to Tavily's servers as search queries.
- **Groq API (LLM Inference)** — used to analyse claims against evidence and produce verdicts and reasoning. Claims and evidence snippets are sent to Groq's servers for processing.
- **Supabase** — a database service used to permanently store user-submitted text.

Please refer to the respective privacy policies of Tavily, Groq, and Supabase for information on how they handle data sent to their services.

## 7.3 Data Retention and User Rights

Text submitted for analysis is stored in our secure database (powered by Supabase) to support ongoing service improvement, research, and quality assurance purposes. By submitting text to Cite Me, you consent to this storage.

The following data retention and user rights policies apply:

- **What is stored:** The text content you submit for analysis, along with a timestamp of submission. No personally identifiable information (such as name, email, or IP address) is linked to your submission, as Cite Me does not require account registration.
- **How long data is retained:** Submitted text may be retained indefinitely for research and service improvement purposes, unless a deletion request is received.
- **Your rights:** You have the right to request deletion of any data you have submitted. To make a deletion request, please contact us with a description of the content you submitted and the approximate date of submission.
- **Legal basis for storage (GDPR):** For users in the United Kingdom and European Union, our legal basis for storing submitted text is legitimate interest — specifically, improving the accuracy and performance of our fact-verification system. We do not use submitted data for advertising or commercial profiling.
- **Data security:** All data is stored securely via Supabase's encrypted cloud infrastructure. Access is restricted to the development team only.

## 7.4 Cookies

Cite Me does not use tracking cookies or advertising cookies. The application does not display third-party advertisements. Any cookies used are strictly functional and necessary for the operation of the web application.