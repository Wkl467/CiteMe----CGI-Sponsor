# 1. Introduction

## 1.1 Problem

In an era of information overload, users across academic, journalistic, and general research contexts struggle to verify the accuracy of claims they encounter or produce. Manually cross-referencing sources for every factual statement is time-consuming, inconsistent, and prone to human bias. There is a clear need for an automated system that can assess the credibility of text-based claims at scale.

## 1.2 Goals

CiteMe aims to solve this by providing an intelligent, automated fact-checking pipeline.

Its core goals are to:

- Extract discrete factual claims from any input text.
- Retrieve credible supporting or contradicting evidence from the web.
- Assess the reliability of retrieved evidence using domain authority and semantic relevance metrics.
- Deliver a clear, transparent credibility verdict to the user, accompanied by source references and human-readable reasoning.

The system is designed to be accessible to non-technical users through a clean web interface, while also exposing a structured REST API for programmatic integration by developers.

## 1.3 Scope

The system accepts free-form text or a URL as input. It segments that input into individual clauses, distinguishes checkable factual claims from opinions or non-claims, searches the web for relevant evidence per claim, and produces a scored analysis with graded verdicts and source references.

The application is composed of two primary components: a Python backend responsible for all analysis and scoring logic, and a React/Next.js frontend that provides the user interface. The system supports both cloud-based LLM inference via the Groq API and locally-hosted inference via Ollama, enabling use in both online and privacy-preserving offline contexts. Results can be saved and shared via uniquely generated links, with optional password protection managed through a cloud database.

## 1.4 Audience for this Manual

This software manual is written for experienced programmers who will maintain or extend the existing CiteMe codebase. Familiarity with Python (FastAPI, asyncio, common NLP/ML libraries), TypeScript/React (Next.js App Router), and basic web concepts (REST, CORS, environment-based configuration) is assumed. Detailed line-by-line code documentation is provided inline within the source tree; this manual focuses on conceptual implementation, the rationale behind design choices, and the relationships between components.
