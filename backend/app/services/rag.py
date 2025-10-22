from app.services.embedding import embed_query, vector_search
from app.services.llm_provider import get_llm_response
from app.services.language_detector import detect_language
from app.db.mongo import get_database, log_query
from app.utils.text_chunker import clean_text
from app.config import settings
import logging
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

async def handle_rag_query(user_id: str, query: str, language: str = "en") -> dict:
    query_id = str(uuid.uuid4())
    start_time = datetime.utcnow()
    
    try:
        logger.info(f"[{query_id}] Starting RAG pipeline")
        
        # Detect language
        detected_language = language
        if language == "auto":
            detected_language = detect_language(query)
            logger.info(f"[{query_id}] Detected language: {detected_language}")
        
        # Clean query
        cleaned_query = clean_text(query)
        logger.info(f"[{query_id}] Cleaned query: {cleaned_query[:100]}")
        
        if not cleaned_query or len(cleaned_query) < 3:
            return create_error_response("Query too short", detected_language, query_id)
        
        # Embed query
        try:
            query_embedding = embed_query(cleaned_query)
            logger.info(f"[{query_id}] Query embedded")
        except Exception as e:
            logger.error(f"[{query_id}] Embedding failed: {str(e)}")
            return create_error_response("Failed to process query", detected_language, query_id)
        
        # Vector search
        try:
            passages = vector_search(
                query_embedding,
                k=settings.RAG_TOP_K,
                threshold=settings.RAG_SIMILARITY_THRESHOLD
            )
            logger.info(f"[{query_id}] Retrieved {len(passages)} passages")
        except Exception as e:
            logger.error(f"[{query_id}] Vector search failed: {str(e)}")
            passages = []
        
        if not passages:
            return create_no_results_response(cleaned_query, detected_language, query_id)
        
        # Build context
        context = build_context(passages)
        
        # Build prompt
        prompt = build_prompt(cleaned_query, context, detected_language)
        
        # Get LLM response
        try:
            llm_response = await get_llm_response(prompt, language=detected_language)
            logger.info(f"[{query_id}] LLM response received")
        except Exception as e:
            logger.error(f"[{query_id}] LLM failed: {str(e)}")
            return create_error_response("Failed to generate response", detected_language, query_id)
        
        # Structure response
        structured_response = {
            "answer": llm_response.get("result", "No answer generated"),
            "sources": extract_sources(passages),
            "confidence": llm_response.get("confidence", 0.7),
            "followups": llm_response.get("followups", []),
            "language": detected_language,
            "query_id": query_id
        }
        
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        
        # Log query
        try:
            await log_query(
                user_id=user_id,
                query=query,
                cleaned_query=cleaned_query,
                answer=structured_response["answer"],
                passages=passages,
                language=detected_language,
                confidence=structured_response["confidence"],
                processing_time=processing_time,
                query_id=query_id
            )
        except Exception as e:
            logger.error(f"Failed to log query: {str(e)}")
        
        return structured_response
        
    except Exception as e:
        logger.error(f"[{query_id}] RAG pipeline error: {str(e)}", exc_info=True)
        return create_error_response("An error occurred", language, query_id)

def build_context(passages: list, max_length: int = None) -> str:
    if max_length is None:
        max_length = settings.RAG_MAX_CONTEXT_LENGTH
    
    context_parts = []
    current_length = 0
    
    for idx, passage in enumerate(passages, 1):
        content = passage.get("content", "").strip()
        source = passage.get("meta", {}).get("scheme", "Unknown")
        passage_text = f"[Source {idx}: {source}]\n{content}\n"
        
        if current_length + len(passage_text) > max_length:
            break
        
        context_parts.append(passage_text)
        current_length += len(passage_text)
    
    return "\n---\n".join(context_parts)

def build_prompt(query: str, context: str, language: str) -> str:
    system_instruction = f"""You are Sarkaar Saathi, an AI assistant for Indian government schemes.

Your role:
1. Provide accurate information based ONLY on the provided context
2. Cite sources using [Source X] format
3. Answer in {language} language
4. Be helpful and respectful
5. Acknowledge limitations if information is not in context

Response Format (JSON):
{{
    "result": "Your detailed answer with citations",
    "confidence": 0.0-1.0,
    "followups": ["Question 1?", "Question 2?"]
}}"""

    prompt = f"""{system_instruction}

CONTEXT:
{context}

USER QUESTION: {query}

Provide answer based ONLY on the context above."""

    return prompt

def extract_sources(passages: list) -> list:
    sources = []
    for idx, passage in enumerate(passages, 1):
        meta = passage.get("meta", {})
        source = {
            "source_id": idx,
            "scheme": meta.get("scheme", "Unknown"),
            "category": meta.get("category", "General"),
            "state": meta.get("state", "All India"),
            "relevance_score": round(passage.get("score", 0.0), 3)
        }
        sources.append(source)
    return sources

def create_error_response(message: str, language: str, query_id: str) -> dict:
    return {
        "answer": message,
        "sources": [],
        "confidence": 0.0,
        "followups": [],
        "language": language,
        "query_id": query_id
    }

def create_no_results_response(query: str, language: str, query_id: str) -> dict:
    return {
        "answer": f"I couldn't find information about '{query}' in my database.",
        "sources": [],
        "confidence": 0.0,
        "followups": ["What are popular schemes?", "Show schemes for farmers"],
        "language": language,
        "query_id": query_id
    }
