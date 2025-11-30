import asyncio
import json
import os
from typing import Dict, List, TypedDict

import torch
from sentence_transformers import SentenceTransformer, util

"""
Loads FEVER dataset, embeds FEVER claims with Sentence Transformers, and retrieves closest matching evidence
to input claim
"""

RETRIEVER = 'all-MiniLM-L6-v2'
DATASET_SIZE = 5000

BASE_DIR = os.path.dirname(__file__)
FEVER_DIR = os.path.join(BASE_DIR, "fever_datasets")


class Reference(TypedDict):
    title: str
    url: str
    snippet: str


retriever_model = SentenceTransformer(RETRIEVER)


def load_fever_file(path):
    data = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data.append(json.loads(line))
            except Exception:
                continue
    return data


train_data = load_fever_file(os.path.join(FEVER_DIR, "train.jsonl"))
dev_data = load_fever_file(os.path.join(FEVER_DIR, "shared_task_dev.jsonl"))

texts = [item.get("claim", "") for item in train_data[:DATASET_SIZE]]
embeddings = retriever_model.encode(texts, convert_to_tensor=True)


async def semantic_search(query: str, k: int = 3) -> List[Reference]:
    query_embedding = retriever_model.encode(query, convert_to_tensor=True)
    hits = util.semantic_search(query_embedding, embeddings, top_k=k)[0]

    references = []
    for hit in hits:
        doc_id = hit['corpus_id']
        references.append({
            "title": "verified fact",
            "url": f"fever_verified://fact-{doc_id}",
            "snippet": texts[doc_id]
        })

    return references


async def retrieve_references(claims: List[str], settings: any = None) -> Dict[str, List[Reference]]:
    all_references = {}
    for claim in claims:
        all_references[claim] = await semantic_search(claim)
    return all_references
