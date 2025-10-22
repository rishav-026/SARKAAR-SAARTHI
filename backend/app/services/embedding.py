from sentence_transformers import SentenceTransformer
from app.config import settings
from app.db.vector_store import get_vector_store
import numpy as np
import logging

logger = logging.getLogger(__name__)

_embedding_model = None

def get_embedding_model() -> SentenceTransformer:
    global _embedding_model
    if _embedding_model is None:
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        try:
            _embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info(f"✅ Embedding model loaded")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {str(e)}")
            raise
    return _embedding_model

def embed_query(text: str) -> np.ndarray:
    try:
        model = get_embedding_model()
        embedding = model.encode([text], normalize_embeddings=True, show_progress_bar=False)[0]
        return embedding
    except Exception as e:
        logger.error(f"Query embedding failed: {str(e)}")
        raise

def embed_documents(texts: list) -> np.ndarray:
    try:
        model = get_embedding_model()
        logger.info(f"Embedding {len(texts)} documents...")
        embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=True, batch_size=32)
        logger.info(f"✅ Embedded {len(texts)} documents")
        return embeddings
    except Exception as e:
        logger.error(f"Document embedding failed: {str(e)}")
        raise

def vector_search(query_embedding: np.ndarray, k: int = 5, threshold: float = 0.7) -> list:
    try:
        vector_store = get_vector_store()
        if vector_store is None:
            logger.warning("Vector store not initialized")
            return []
        
        results = vector_store.search(query_embedding, k=k, threshold=threshold)
        logger.info(f"Vector search returned {len(results)} results")
        return results
    except Exception as e:
        logger.error(f"Vector search error: {str(e)}")
        return []
