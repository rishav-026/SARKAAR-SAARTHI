from fastapi import APIRouter, Depends
from app.db.mongo import get_database
from app.db.vector_store import get_vector_store
from app.config import settings
import time
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Sarkaar Saathi API",
        "timestamp": time.time(),
        "version": "1.0.0"
    }

@router.get("/health/detailed")
async def detailed_health_check(db=Depends(get_database)):
    health_status = {
        "status": "healthy",
        "timestamp": time.time(),
        "services": {},
        "config": {}
    }
    
    # Check MongoDB
    try:
        await db.command("ping")
        health_status["services"]["mongodb"] = {
            "status": "healthy",
            "uri": "connected"
        }
    except Exception as e:
        logger.error(f"MongoDB health check failed: {str(e)}")
        health_status["services"]["mongodb"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Check Vector Store
    try:
        vector_store = get_vector_store()
        if vector_store:
            health_status["services"]["vector_store"] = {
                "status": "healthy",
                "type": settings.VECTOR_DB
            }
        else:
            health_status["services"]["vector_store"] = {
                "status": "not_initialized",
                "type": settings.VECTOR_DB
            }
    except Exception as e:
        logger.error(f"Vector store health check failed: {str(e)}")
        health_status["services"]["vector_store"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_status["status"] = "degraded"
    
    # Configuration status
    health_status["config"] = {
        "llm_provider": settings.LLM_PROVIDER,
        "vector_db": settings.VECTOR_DB,
        "supported_languages": len(settings.SUPPORTED_LANGUAGES),
        "environment": settings.ENV
    }
    
    return health_status
