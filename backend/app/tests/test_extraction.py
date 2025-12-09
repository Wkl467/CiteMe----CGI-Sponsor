# Unit tests for information extraction functionality
# Tests the NLP pipeline and extraction endpoints

import pytest
from backend.app.services.nlp_pipeline import extract_claims, extract_entities

def test_extract_entities():
    """Test entity extraction from sample text"""
    text = "Barack Obama was the 44th President of the United States."
    entities = extract_entities(text)
    assert len(entities) > 0
    assert any(e["label"] == "PERSON" for e in entities)

def test_extract_claims():
    """Test claim extraction from sample text"""
    text = "The Earth revolves around the Sun."
    claims = extract_claims(text)
    # TODO: Add proper assertions once ClaimBERT is integrated
    assert isinstance(claims, list)


