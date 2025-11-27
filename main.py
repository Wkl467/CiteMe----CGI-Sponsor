from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict

import retrieval
import scoring
from config import Settings, get_settings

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
    version="1.0.0"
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
async def handle_retrieval(request: RetrievalRequest, settings: Settings = Depends(get_settings)):
    retrieval_result = await retrieval .retrieve_references(request.claims, settings)
    final_results = []
    for claim in request.claims:
        references = retrieval_result.get(claim, [])
