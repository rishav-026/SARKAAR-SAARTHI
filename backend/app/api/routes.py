from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import List, Optional
import logging
from datetime import datetime

from app.services.rag import handle_rag_query
from app.services.stt_tts import transcribe_audio
from app.db.mongo import get_database
from app.utils.pdf_loader import ingest_pdf
from app.api.dependencies import get_current_user, get_admin_user
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

class QueryRequest(BaseModel):
    user_id: str
    query: str
    language: str = "en"
    audio: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    confidence: float
    followups: List[str]
    language: str
    query_id: str

@router.post("/query", response_model=QueryResponse)
async def query_endpoint(
    request: QueryRequest,
    db=Depends(get_database),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Validate language
        if request.language not in settings.SUPPORTED_LANGUAGES and request.language != "auto":
            raise HTTPException(400, f"Unsupported language")
        
        # Handle audio
        query_text = request.query
        if request.audio:
            logger.info(f"Transcribing audio for user {request.user_id}")
            try:
                query_text = await transcribe_audio(request.audio, lang=request.language)
                logger.info(f"Transcribed: {query_text}")
            except Exception as e:
                logger.error(f"Transcription failed: {str(e)}")
                raise HTTPException(400, f"Audio transcription failed: {str(e)}")
        
        # Validate query
        if not query_text or len(query_text.strip()) < 3:
            raise HTTPException(400, "Query too short")
        
        # Process query
        logger.info(f"Processing query: {query_text[:100]}...")
        answer = await handle_rag_query(
            user_id=request.user_id,
            query=query_text,
            language=request.language
        )
        
        # Update user query count
        if current_user:
            await db.users.update_one(
                {"email": current_user["email"]},
                {"$inc": {"query_count": 1}}
            )
        
        return answer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query error: {str(e)}", exc_info=True)
        raise HTTPException(500, f"Query processing failed: {str(e)}")

@router.get("/schemes/{scheme_id}")
async def get_scheme(scheme_id: str, db=Depends(get_database)):
    scheme = await db.schemes.find_one({"id": scheme_id})
    if not scheme:
        raise HTTPException(404, "Scheme not found")
    scheme["_id"] = str(scheme["_id"])
    await db.schemes.update_one({"id": scheme_id}, {"$inc": {"views": 1}})
    return scheme

@router.get("/schemes")
async def list_schemes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db=Depends(get_database)
):
    query = {}
    if category:
        query["category"] = category
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"description": {"$regex": search, "$options": "i"}}
        ]
    
    schemes = await db.schemes.find(query).skip(skip).limit(limit).to_list(length=limit)
    for s in schemes:
        s["_id"] = str(s["_id"])
    
    total = await db.schemes.count_documents(query)
    
    return {
        "schemes": schemes,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.post("/admin/upload-scheme")
async def upload_scheme(
    file: UploadFile = File(...),
    title: str = Form(...),
    category: str = Form("General"),
    state: str = Form("All India"),
    current_user: dict = Depends(get_admin_user),
    db=Depends(get_database)
):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(400, "Only PDF files allowed")
    
    content = await file.read()
    file_size = len(content)
    
    if file_size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(400, f"File too large (max {settings.MAX_FILE_SIZE_MB}MB)")
    
    try:
        logger.info(f"Admin {current_user['email']} uploading: {title}")
        await file.seek(0)
        chunks = await ingest_pdf(file.file, title=title, category=category, state=state)
        
        await db.uploads.insert_one({
            "title": title,
            "filename": file.filename,
            "category": category,
            "state": state,
            "uploaded_by": current_user["email"],
            "chunks_count": len(chunks),
            "file_size_bytes": file_size,
            "timestamp": datetime.utcnow()
        })
        
        return {
            "success": True,
            "title": title,
            "chunks_added": len(chunks)
        }
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(500, f"Upload failed: {str(e)}")
