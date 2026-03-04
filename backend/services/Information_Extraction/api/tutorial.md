# NLP API Usage Guide

This document provides a detailed guide on how to use the `api` package within the **Information Extraction** module. It is designed for developers who need to seamlessly integrate our NLP capabilities (claim detection, entity extraction, etc.) into other parts of the backend.

## 1. Overview

The `api` package acts as the unified bridge between the complex underlying NLP logic and the rest of the application.

** Important:** You should **always** use the functions provided in `nlp_api.py` rather than importing the internal service files (`claim_detection.py`, `entity_detection.py`, etc.) directly. This ensures models are loaded efficiently using the Singleton pattern and provides a consistent data structure.

---

## 2. How to Import

To use the NLP capabilities, import the necessary functions from the `nlp_api` module.

*(Assuming your project root is `backend/`)*:
```python
from services.Information_Extraction.api.nlp_api import analyze_text, analyze_sentence, get_keywords_only
```

---

## 3. Available Functions

### A. `analyze_text` (Main Function)
This is the primary function you will use. It runs the entire NLP pipeline—including intelligent clause splitting, Claim Detection, Entity Extraction, and Keyword Extraction—on the input text.

**Signature:**
```python
def analyze_text(
    text: str,
    include_claims: bool = True,
    include_entities: bool = True,
    include_keywords: bool = True,
    max_keywords: int = 10
) -> dict
```

**Parameters:**
* **`text`** *(str)*: The raw text content you want to analyze.
* **`include_claims`** *(bool)*: Whether to detect factual claims. Default: `True`.
* **`include_entities`** *(bool)*: Whether to extract named entities. Default: `True`.
* **`include_keywords`** *(bool)*: Whether to extract keywords. Default: `True`.
* **`max_keywords`** *(int)*: Maximum number of keywords to extract per sentence. Default: `10`.

**Returns:** A dictionary containing the analysis results, statistics, and a list of segmented clauses with their respective claims, entities, and keywords.

### B. `analyze_sentence`
Analyzes a single, pre-segmented sentence. Useful if you have already split your text or only need to check a short string.

**Signature:**
```python
def analyze_sentence(
    sentence: str,
    include_claims: bool = True,
    include_entities: bool = True,
    include_keywords: bool = True,
    max_keywords: int = 5
) -> dict
```

### C. `get_keywords_only`
A lightweight helper function to quickly extract keywords from a text without running the heavier claim and entity analysis models.

**Signature:**
```python
def get_keywords_only(text: str, top_n: int = 10) -> list
```

---

## 4. Complete Usage Example

Here is a practical script demonstrating how to call the API in a real backend scenario:

```python
from services.Information_Extraction.api.nlp_api import analyze_text

def run_analysis():
    # 1. Define input text
    sample_text = "Elon Musk stated that SpaceX will launch a new rocket from Texas next month. I think it is amazing."
    
    # 2. Process the text
    print("Processing text...")
    # Note: The first call might take a few seconds to load the models into memory.
    result = analyze_text(sample_text)
    
    # 3. Access the results
    if result.get('success'):
        print("\n--- Analysis Results ---")
        print(f"Total Sentences/Clauses: {result['total_sentences']}")
        
        for i, sentence_data in enumerate(result['sentences']):
            print(f"\nSentence {i+1}: {sentence_data['text']}")
            
            # Check for claims
            if sentence_data.get('is_claim'):
                print(f"  [!] Claim Detected (Confidence: {sentence_data['claim_score']})")
            
            # Check for entities
            entities = sentence_data.get('entities', [])
            if entities:
                print(f"  Entities: {entities}")
            
            # Check for keywords
            keywords = sentence_data.get('keywords', [])
            if keywords:
                print(f"  Keywords: {keywords}")
    else:
        print(f"Error: {result.get('error')}")

if __name__ == "__main__":
    run_analysis()
```

---

## 5. Response Data Structure

The `analyze_text` function returns a JSON-compatible dictionary. Here is an example of the expected payload:

```json
{
  "success": true,
  "total_sentences": 1,
  "sentences": [
    {
      "text": "SpaceX will launch a new rocket from Texas next month",
      "is_claim": true,
      "claim_score": 0.98,
      "entities": [
        ["SpaceX", "ORG"],
        ["Texas", "GPE"],
        ["next month", "DATE"]
      ],
      "keywords": ["SpaceX", "Rocket", "Launch", "Texas"]
    }
  ],
  "statistics": {
    "claim_count": 1,
    "entity_count": 3,
    "keyword_count": 4
  }
}
```
