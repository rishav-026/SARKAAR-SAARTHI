"""
Test Embedding Service
"""
import pytest
import numpy as np
from app.services.embedding import embed_query, embed_documents


def test_embed_query():
    """Test query embedding"""
    text = "What is PM-KISAN scheme?"
    
    embedding = embed_query(text)
    
    assert isinstance(embedding, np.ndarray)
    assert len(embedding) > 0
    assert len(embedding) == 768  # Default embedding dimension


def test_embed_documents():
    """Test document embedding"""
    texts = [
        "Document 1 content",
        "Document 2 content",
        "Document 3 content"
    ]
    
    embeddings = embed_documents(texts)
    
    assert isinstance(embeddings, np.ndarray)
    assert len(embeddings) == 3
    assert embeddings.shape[1] == 768  # Embedding dimension
