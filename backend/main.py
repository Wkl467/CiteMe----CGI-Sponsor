import os
import sys
from dotenv import load_dotenv
load_dotenv()

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from typing import Dict, List

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import backend.services.Evidence_Retrieval.retrieval as retrieval
import backend.services.Evidence_Retrieval.scoring as scoring
from services.Information_Extraction.api.nlp_api import analyze_sentence, analyze_text

class RetrievalRequest(BaseModel):
    text: str

class ReferenceModel(BaseModel):
    claim: str
    is_claim: bool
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
    return {
        "status": "CiteMe is running!",
        "version": "1.0.0",
    }

@app.post("/retrieve-references", response_model=RetrievalResponse)
async def handle_retrieval(message: RetrievalRequest):

    claims = []
    notClaims = []
    order = []
    texts = message.text.split('.') ## ISSUE: splitting by period might not be the best way to split sentences, NLP model need to be used here
    for text in texts:
        if text == "":
            continue
        result = analyze_sentence(text)
        print(result)
        # ISSUE: the function might not success, need error handling
        if result['is_claim']:
            claims.append(result['text'] + '.')
            order.append(True)
        else:
            notClaims.append(result['text'] + '.')
            order.append(False)
        

    # Retrieve evidence using Tavily
    retrieval_result = await retrieval.retrieve_references(claims)

    final_results = []
    claim_idx = 0
    for i, is_claim in enumerate(order):
        if is_claim:
            claim = claims[claim_idx]
            claim_idx += 1
            
            # Get references for this claim
            retrieved_refs = retrieval_result.get(claim, [])

            # Calculate truth score and verdict using LLM
            score_result = scoring.check_claim(claim, retrieved_refs)

            final_results.append(
                ReferenceModel(
                    claim=claim,
                    is_claim=True,
                    verdict=score_result["verdict"],
                    truth_score=score_result["truth_score"],
                    reasoning=score_result["reasoning"],
                    references=retrieved_refs,
                )
            )
        else:
            not_claim = notClaims[i - claim_idx]
            
            final_results.append(
                ReferenceModel(
                    claim=not_claim,
                    is_claim=False,
                    verdict="false",
                    truth_score=0.0,
                    reasoning="Not a claim",
                    references=[],
                )
            )

    return RetrievalResponse(retrieved_references=final_results)

