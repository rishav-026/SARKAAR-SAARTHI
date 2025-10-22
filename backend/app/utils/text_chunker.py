"""
Text Chunking and Cleaning Utilities
"""
import re
from typing import List
from app.config import settings
import logging

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """
    Clean and normalize text
    
    Operations:
    - Remove extra whitespace
    - Fix line breaks
    - Remove special characters
    - Normalize Unicode
    
    Args:
        text: Raw text
    
    Returns:
        Cleaned text
    """
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove excessive newlines
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Trim
    text = text.strip()
    
    return text


def chunk_text(
    text: str,
    chunk_size: int = None,
    overlap: int = None
) -> List[str]:
    """
    Split text into overlapping chunks
    
    Args:
        text: Text to chunk
        chunk_size: Maximum chunk size in characters
        overlap: Overlap between chunks in characters
    
    Returns:
        List of text chunks
    """
    if chunk_size is None:
        chunk_size = settings.RAG_CHUNK_SIZE
    
    if overlap is None:
        overlap = settings.RAG_CHUNK_OVERLAP
    
    if not text:
        return []
    
    # Split into sentences first (rough approximation)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # If adding this sentence would exceed chunk_size, save current chunk
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Keep overlap
            words = current_chunk.split()
            overlap_words = words[-min(10, len(words)):]  # Keep last 10 words
            current_chunk = ' '.join(overlap_words) + ' ' + sentence
        else:
            current_chunk += ' ' + sentence
    
    # Add the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    logger.info(f"Created {len(chunks)} chunks from {len(text)} characters")
    
    return chunks


def extract_keywords(text: str, top_n: int = 10) -> List[str]:
    """
    Extract keywords from text (simple frequency-based)
    
    Args:
        text: Input text
        top_n: Number of top keywords to return
    
    Returns:
        List of keywords
    """
    # Remove stopwords (simple implementation)
    stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
    
    # Tokenize and clean
    words = re.findall(r'\b\w+\b', text.lower())
    words = [w for w in words if w not in stopwords and len(w) > 3]
    
    # Count frequency
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [word for word, freq in sorted_words[:top_n]]
