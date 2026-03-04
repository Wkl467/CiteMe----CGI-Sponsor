# Information Extraction Module Overview

## 1. Introduction

The **Information Extraction** module is a core component of the CiteMe backend system. It is designed to analyze raw text and extract structured intelligence to prepare it for fact-checking. It combines multiple advanced Natural Language Processing (NLP) techniques to accurately identify factual claims, named entities, and significant keywords from user inputs.



---

## 2. Folder Structure

Below is the directory structure of the module, outlining the core services and the API wrapper:

```text
Information_Extraction/
├── claim_detection.py             # Logic for distinguishing factual claims from opinions
├── entity_extraction.py           # Logic for identifying people, orgs, locations, etc.
├── keyword_extraction.py          # Logic for extracting main topics/keywords
├── nlp_pipeline.py                # The orchestrator that combines the three services above
├── __pycache__/                   # Compiled Python files
└── api/                           # External interface package
    ├── __init__.py                # Initializes 'api' as a Python package
    ├── nlp_api.py                 # The main entry point for other backend modules
    └── personal_example_usage.py  # Script demonstrating how to run the code locally
```

---

## 3. File Descriptions & Functionality

### 1. `claim_detection.py`
* **Role:** Claim vs. Opinion Classifier
* **Functionality:** Utilizes Zero-Shot Classification models (e.g., `facebook/bart-large-mnli`) to evaluate sentences. It assigns a confidence score indicating whether a sentence is an objective, checkable factual claim or merely a subjective opinion/comment. Sentences with high opinion cues (like "I think") are heavily penalized.

### 2. `entity_extraction.py`
* **Role:** Named Entity Recognition (NER)
* **Functionality:** Scans the text using transformer-based models (e.g., `spaCy`'s `en_core_web_trf`) to identify and classify specific entities. Common extractions include Person Names (`PERSON`), Organizations (`ORG`), Geopolitical Entities (`GPE`), and Dates (`DATE`).

### 3. `keyword_extraction.py`
* **Role:** Topic Extraction
* **Functionality:** Leverages `KeyBERT` to extract the most semantically relevant words or phrases that perfectly summarize the core topics of the input text.

### 4. `nlp_pipeline.py`
* **Role:** Internal Controller
* **Functionality:** Acts as the central orchestrator that initializes the three ML extractors mentioned above. It takes raw text, handles sentence tokenization, runs all three independent analyses concurrently, and aggregates the structured results into a single payload.

### 5. `api/nlp_api.py`
* **Role:** Public Interface (The Wrapper)
* **Functionality:** This is the unified gateway designed for the rest of the backend system (like `main.py`). It implements intelligent clause splitting and the Singleton pattern for model loading, simplifying the complex underlying pipeline into robust, easy-to-call functions such as `analyze_text`.