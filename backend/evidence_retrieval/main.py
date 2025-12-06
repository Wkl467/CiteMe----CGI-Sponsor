import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from typing import Dict, List

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import groq_retrieval
import scoring
from config import Settings, get_settings
from groq_doc_analysis import DocumentAnalyzer


class RetrievalRequest(BaseModel):
    claims: List[str]


class ReferenceModel(BaseModel):
    claim: str
    truth_score: float
    verdict: str
    best_evidence: str
    references: List[Dict[str, str]]


class RetrievalResponse(BaseModel):
    retrieved_references: List[ReferenceModel]


app = FastAPI(
    title="CiteMe Backend API",
    description="Pipeline",
    version="1.0.0",
)

doc_analyzer = DocumentAnalyzer(api_key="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")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "CiteMe is running!"}


@app.post("/retrieve-references", response_model=RetrievalResponse)
async def handle_retrieval(
    request: RetrievalRequest,
    settings: Settings = Depends(get_settings),
):
    retrieval_result = await groq_retrieval.retrieve_references(request.claims, settings)

    final_results = []

    for claim in request.claims:
        retrieved_refs = retrieval_result.get(claim, [])

        doc_analysis = doc_analyzer.analyze_document(
            document_content=str(retrieved_refs),
            claim=claim,
        )

        doc_ref = {
            "title": "groq_doc_analysis",
            "url": "groq://doc-analysis",
            "snippet": doc_analysis["full_response"]
        }

        combined_references = retrieved_refs + [doc_ref]

        score_result = scoring.calculate_truth_score(claim, combined_references)

        final_results.append(
            ReferenceModel(
                claim=claim,
                truth_score=score_result["truth_score"],
                verdict=score_result["verdict"],
                best_evidence=score_result["best_evidence"],
                references=combined_references,
            )
        )

    return RetrievalResponse(retrieved_references=final_results)

