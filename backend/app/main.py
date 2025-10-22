"""
Main FastAPI Application Entry Point
Sarkaar Saathi - Government Scheme AI Assistant
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime

from app.config import settings
from app.api.routes import router as api_router
from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.db.mongo import connect_to_mongo, close_mongo_connection
from app.db.vector_store import initialize_vector_store
from app.middleware.rate_limiter import RateLimitMiddleware
from app.middleware.error_handler import error_handler_middleware
from app.utils.logger import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    Runs startup and shutdown logic
    """
    # Startup
    logger.info("=" * 60)
    logger.info("🚀 Starting Sarkaar Saathi Backend...")
    logger.info(f"Environment: {settings.ENV}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    
    try:
        # Connect to MongoDB
        logger.info("Connecting to MongoDB...")
        await connect_to_mongo()
        logger.info("✅ MongoDB connected")
        
        # Initialize Vector Store
        logger.info("Initializing Vector Store...")
        initialize_vector_store()
        logger.info("✅ Vector Store initialized")
        
        logger.info("✅ Backend ready!")
        logger.info(f"API running on: http://{settings.API_HOST}:{settings.API_PORT}")
        logger.info(f"API Docs: http://{settings.API_HOST}:{settings.API_PORT}/docs")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Startup failed: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("=" * 60)
    logger.info("🛑 Shutting down Sarkaar Saathi Backend...")
    await close_mongo_connection()
    logger.info("✅ MongoDB disconnected")
    logger.info("👋 Backend stopped successfully")
    logger.info("=" * 60)


# Initialize FastAPI app
app = FastAPI(
    title="Sarkaar Saathi API",
    description="RAG-based AI Assistant for Indian Government Schemes - Multilingual Support",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate Limiting Middleware
app.add_middleware(RateLimitMiddleware)


# Global Exception Handler
@app.exception_handler(Exception)
async def custom_exception_handler(request: Request, exc: Exception):
    """Handle all uncaught exceptions"""
    return await error_handler_middleware(request, exc)


# Include Routers
app.include_router(health_router, tags=["Health Check"])
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(api_router, prefix="/api", tags=["Main API"])


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "message": "Welcome to Sarkaar Saathi API 🇮🇳",
        "version": "1.0.0",
        "description": "Multilingual RAG-based Government Scheme Assistant",
        "docs": "/docs",
        "health": "/health",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/info")
async def info():
    """API information endpoint"""
    return {
        "app_name": settings.APP_NAME,
        "version": "1.0.0",
        "environment": settings.ENV,
        "supported_languages": settings.SUPPORTED_LANGUAGES,
        "llm_provider": settings.LLM_PROVIDER,
        "vector_db": settings.VECTOR_DB
    }


@app.get("/ping")
async def ping():
    """Simple ping endpoint"""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
