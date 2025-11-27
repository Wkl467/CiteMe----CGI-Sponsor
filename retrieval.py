import asyncio
from typing import List, Dict, TypedDict
from sentence_transformers import SentenceTransformer, util
from datasets import load_dataset
import torch

RETRIEVER = 'all-MiniLM-L6-v2'
DATASET_SIZE = 5000
retriever_model = SentenceTransformer(RETRIEVER)

dataset = load_dataset("fever", "v1.0", split=f"train[:{5000}]")
texts = dataset['claim']
embeddings = retriever_model.encode(texts, convert_to_tensor=True)
                       

class Reference(TypedDict):
    title: str
    url: str
    snippet: str

# Search Function

async def semantic_search(query: str, k:int = 3) -> List[Reference]:
    query_embedding = retriever_model.encode(query, convert_to_tensor=True)
    hits = util.semantic_search(query_embedding, embeddings, top_k=k)[0]
    references: List[Reference] = []
    for hit in hits:
        score = hit['score']
        doc_id = hit['corpus_id']

        fact_text = texts[doc_id]
        ref_url = f"fever_verified://fact-{doc_id}"

        references.append({
            "title": "verified fact",
            "url": ref_url,
            "snippet": fact_text
        })

    return references
# Main Retrieval Function

async def retrieve_references(claims: List[str], settings: any = None) -> Dict[str, List[Reference]]:
    all_references = {}
    for claim in claims:
        refs = await semantic_search(claim)


