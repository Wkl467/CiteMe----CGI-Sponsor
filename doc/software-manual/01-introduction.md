# 1. Introduction

## 1.1 Problem Statement

In the contemporary information landscape, the proliferation of misinformation and unverified claims poses a significant challenge to researchers, journalists, students, and the general public. Manually verifying the truthfulness of textual assertions is a time-consuming and labour-intensive process that requires domain expertise, access to credible sources, and systematic evaluation methodologies.

**CiteMe** is an automated citation and fact-checking system designed to address this problem. The system accepts free-form text input, automatically identifies factual claims within the text, retrieves relevant evidence from authoritative web sources, and produces credibility scores with supporting reasoning for each assertion.

## 1.2 Goals

The primary goals of the CiteMe project are:

1. **Automated Claim Detection** — Automatically segment input text into sentences and classify each as a factual claim or non-claim (e.g., opinion, question) using state-of-the-art NLP models.
2. **Evidence Retrieval** — Search the web for relevant, high-quality evidence that supports or contradicts each identified claim using the Tavily Search API.
3. **Credibility Scoring** — Produce a transparent, multi-factor credibility score for each claim based on source domain authority, semantic relevance of evidence, and LLM-based verdict analysis.
4. **User-Friendly Presentation** — Present results through an intuitive, modern web interface that highlights claims inline with colour-coded credibility grades and provides detailed drill-down reports.
5. **Extensibility** — Maintain a modular, service-oriented architecture that allows independent development, testing, and replacement of individual pipeline components.

## 1.3 Scope

The system covers the following functional areas:

| Functional Area | Description |
|---|---|
| Information Extraction | Sentence segmentation, claim detection, named entity recognition, keyword extraction |
| Evidence Retrieval | Web search via Tavily API, source diversity enforcement, semantic relevance scoring |
| Credibility Scoring | LLM-based verdict generation (via Groq / Ollama), hybrid truth score calculation |
| Web Scraping | Targeted content extraction from known news and reference sites with anti-crawl resilience |
| Frontend Application | Next.js-based single-page application with real-time result rendering |
| API Layer | RESTful API built with FastAPI serving as the integration point between frontend and backend services |

The system is designed for the English language. It does not currently support multilingual claim detection or evidence retrieval.

## 1.4 Target Audience

This software manual is intended for experienced programmers who will maintain, extend, or deploy the CiteMe system. Familiarity with Python, TypeScript/React, RESTful API design, and basic NLP concepts is assumed.
