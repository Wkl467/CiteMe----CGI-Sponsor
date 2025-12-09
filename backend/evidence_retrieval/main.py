import os
import sys
from dotenv import load_dotenv
load_dotenv()

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from typing import Dict, List

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import retrieval
import scoring
from config import Settings, get_settings


class RetrievalRequest(BaseModel):
    claims: List[str]


class ReferenceModel(BaseModel):
    claim: str
    verdict: str
    truth_score: float
    reasoning: str
    references: List[Dict[str, str]]


class RetrievalResponse(BaseModel):
    retrieved_references: List[ReferenceModel]


app = FastAPI(
    title="CiteMe Backend API",
    description="Pipeline",
    version="1.0.0",
)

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
async def handle_retrieval(request: RetrievalRequest):
    # Retrieve evidence using Tavily
    retrieval_result = await retrieval.retrieve_references(request.claims)

    final_results = []

    for claim in request.claims:
        # Get references for this claim
        retrieved_refs = retrieval_result.get(claim, [])

        # Calculate truth score and verdict using LLM
        score_result = scoring.check_claim(claim, retrieved_refs)

        final_results.append(
            ReferenceModel(
                claim=claim,
                verdict=score_result["verdict"],
                truth_score=score_result["truth_score"],
                reasoning=score_result["reasoning"],
                references=retrieved_refs,
            )
        )

    return RetrievalResponse(retrieved_references=final_results)

