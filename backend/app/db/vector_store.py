import faiss
import numpy as np
import json
import os
from typing import List, Dict, Optional
from pathlib import Path
import logging
from app.config import settings

logger = logging.getLogger(__name__)

_vector_store = None

class FAISSVectorStore:
    def __init__(self, index_path: str, metadata_path: str, dimension: int = 768):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.dimension = dimension
        self.index = None
        self.metadata = []
        self._initialize()
    
    def _initialize(self):
        try:
            Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
            
            if os.path.exists(self.index_path):
                self.index = faiss.read_index(self.index_path)
                logger.info(f"✅ Loaded FAISS index: {self.index.ntotal} vectors")
                
                if os.path.exists(self.metadata_path):
                    with open(self.metadata_path, 'r', encoding='utf-8') as f:
                        self.metadata = json.load(f)
                    logger.info(f"✅ Loaded metadata: {len(self.metadata)} entries")
            else:
                self.index = faiss.IndexFlatIP(self.dimension)
                self.metadata = []
                logger.info(f"✅ Created new FAISS index (dim: {self.dimension})")
        except Exception as e:
            logger.error(f"FAISS initialization failed: {str(e)}")
            raise
    
    def add(self, embeddings: np.ndarray, metadata: List[Dict]):
        try:
            embeddings = embeddings.astype('float32')
            self.index.add(embeddings)
            self.metadata.extend(metadata)
            logger.info(f"Added {len(embeddings)} vectors to index")
            self.save()
        except Exception as e:
            logger.error(f"Failed to add vectors: {str(e)}")
            raise
    
    def search(self, query_embedding: np.ndarray, k: int = 5, threshold: float = 0.7) -> List[Dict]:
        try:
            if self.index.ntotal == 0:
                logger.warning("Index is empty")
                return []
            
            query_embedding = np.array([query_embedding], dtype='float32')
            scores, indices = self.index.search(query_embedding, k)
            
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if score >= threshold and idx < len(self.metadata):
                    result = {
                        "content": self.metadata[idx].get("content", ""),
                        "meta": self.metadata[idx].get("meta", {}),
                        "score": float(score)
                    }
                    results.append(result)
            
            logger.info(f"Found {len(results)} results above threshold {threshold}")
            return results
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return []
    
    def save(self):
        try:
            faiss.write_index(self.index, self.index_path)
            with open(self.metadata_path, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
            logger.debug("Index and metadata saved")
        except Exception as e:
            logger.error(f"Failed to save index: {str(e)}")

def initialize_vector_store():
    global _vector_store
    try:
        if settings.VECTOR_DB == "faiss":
            logger.info("Initializing FAISS vector store...")
            _vector_store = FAISSVectorStore(
                index_path=settings.FAISS_INDEX_PATH,
                metadata_path=settings.FAISS_METADATA_PATH,
                dimension=settings.EMBEDDING_DIMENSION
            )
            logger.info("✅ FAISS vector store initialized")
        else:
            raise ValueError(f"Unknown vector DB: {settings.VECTOR_DB}")
    except Exception as e:
        logger.error(f"Vector store initialization failed: {str(e)}")
        raise

def get_vector_store():
    if _vector_store is None:
        logger.warning("Vector store not initialized")
        return None
    return _vector_store

def add_documents(embeddings: np.ndarray, metadata: List[Dict]):
    store = get_vector_store()
    if store:
        store.add(embeddings, metadata)
