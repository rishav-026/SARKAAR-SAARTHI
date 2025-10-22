"""
Test RAG Pipeline
"""
import pytest
from app.services.rag import build_context, build_prompt, extract_sources


def test_build_context():
    """Test context building"""
    passages = [
        {
            "content": "Test content 1",
            "meta": {"scheme": "Test Scheme 1"}
        },
        {
            "content": "Test content 2",
            "meta": {"scheme": "Test Scheme 2"}
        }
    ]
    
    context = build_context(passages)
    
    assert "Test content 1" in context
    assert "Test content 2" in context
    assert "Test Scheme 1" in context
    assert "Test Scheme 2" in context


def test_build_prompt():
    """Test prompt building"""
    query = "What is PM-KISAN?"
    context = "PM-KISAN provides income support to farmers."
    language = "en"
    
    prompt = build_prompt(query, context, language)
    
    assert "PM-KISAN" in prompt
    assert "income support" in prompt
    assert "CONTEXT" in prompt or "RETRIEVED" in prompt


def test_extract_sources():
    """Test source extraction"""
    passages = [
        {
            "content": "Test",
            "meta": {"scheme": "Scheme1", "chunk_id": 0, "url": "http://test.com", "category": "General", "state": "All India"},
            "score": 0.9
        }
    ]
    
    sources = extract_sources(passages)
    
    assert len(sources) == 1
    assert sources[0]["scheme"] == "Scheme1"
    assert sources[0]["relevance_score"] == 0.9
