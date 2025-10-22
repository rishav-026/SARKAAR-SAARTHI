from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
import logging
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)

_mongo_client: Optional[AsyncIOMotorClient] = None
_database = None

async def connect_to_mongo():
    global _mongo_client, _database
    try:
        logger.info(f"Connecting to MongoDB: {settings.MONGO_URI}")
        _mongo_client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
        await _mongo_client.admin.command('ping')
        _database = _mongo_client[settings.MONGO_DB_NAME]
        await create_indexes()
        logger.info(f"✅ Connected to MongoDB: {settings.MONGO_DB_NAME}")
    except Exception as e:
        logger.error(f"❌ MongoDB connection failed: {str(e)}")
        raise

async def close_mongo_connection():
    global _mongo_client
    if _mongo_client:
        _mongo_client.close()
        logger.info("MongoDB connection closed")

def get_database():
    if _database is None:
        raise Exception("Database not initialized")
    return _database

async def create_indexes():
    db = get_database()
    try:
        await db.schemes.create_index("id", unique=True)
        await db.schemes.create_index("category")
        await db.schemes.create_index([("title", "text"), ("description", "text")])
        await db.users.create_index("email", unique=True)
        await db.logs.create_index("user_id")
        await db.logs.create_index("timestamp")
        logger.info("✅ Database indexes created")
    except Exception as e:
        logger.warning(f"Index creation warning: {str(e)}")

async def log_query(user_id, query, cleaned_query, answer, passages, language, confidence, processing_time, query_id):
    db = get_database()
    try:
        log_doc = {
            "query_id": query_id,
            "user_id": user_id,
            "query": query,
            "cleaned_query": cleaned_query,
            "answer": answer,
            "passages": passages,
            "language": language,
            "confidence": confidence,
            "processing_time": processing_time,
            "timestamp": datetime.utcnow()
        }
        await db.logs.insert_one(log_doc)
    except Exception as e:
        logger.error(f"Failed to log query: {str(e)}")
