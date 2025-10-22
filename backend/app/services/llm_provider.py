import httpx
import json
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

async def get_llm_response(prompt: str, language: str = "en") -> dict:
    provider = settings.LLM_PROVIDER.lower()
    logger.info(f"Getting LLM response from: {provider}")
    
    try:
        if provider == "ollama":
            return await get_ollama_response(prompt, language)
        elif provider == "gemini":
            return await get_gemini_response(prompt, language)
        elif provider == "openai":
            return await get_openai_response(prompt, language)
        else:
            return create_fallback_response()
    except Exception as e:
        logger.error(f"LLM error: {str(e)}")
        return create_fallback_response()

async def get_ollama_response(prompt: str, language: str) -> dict:
    try:
        url = f"{settings.OLLAMA_HOST}/api/generate"
        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": settings.OLLAMA_TEMPERATURE,
                "num_predict": settings.OLLAMA_MAX_TOKENS
            }
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            result = response.json()
            raw_response = result.get("response", "")
            
            try:
                cleaned = raw_response.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                cleaned = cleaned.strip()
                
                parsed = json.loads(cleaned)
                return {
                    "result": parsed.get("result", raw_response),
                    "confidence": parsed.get("confidence", 0.8),
                    "followups": parsed.get("followups", [])
                }
            except json.JSONDecodeError:
                return {
                    "result": raw_response,
                    "confidence": 0.7,
                    "followups": []
                }
    except Exception as e:
        logger.error(f"Ollama error: {str(e)}")
        raise

async def get_gemini_response(prompt: str, language: str) -> dict:
    try:
        if not settings.GOOGLE_API_KEY:
            raise ValueError("Google API key not configured")
        
        url = f"https://generativelanguage.googleapis.com/v1/models/{settings.GEMINI_MODEL}:generateContent"
        headers = {"Content-Type": "application/json"}
        params = {"key": settings.GOOGLE_API_KEY}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 500}
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload, headers=headers, params=params)
            response.raise_for_status()
            result = response.json()
            raw_response = result["candidates"][0]["content"]["parts"][0]["text"]
            
            try:
                cleaned = raw_response.strip()
                if cleaned.startswith("```"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                parsed = json.loads(cleaned.strip())
                return {
                    "result": parsed.get("result", raw_response),
                    "confidence": parsed.get("confidence", 0.8),
                    "followups": parsed.get("followups", [])
                }
            except json.JSONDecodeError:
                return {"result": raw_response, "confidence": 0.7, "followups": []}
    except Exception as e:
        logger.error(f"Gemini error: {str(e)}")
        raise

async def get_openai_response(prompt: str, language: str) -> dict:
    # Similar structure to Gemini, using OpenAI API
    return create_fallback_response()

def create_fallback_response() -> dict:
    return {
        "result": "I'm experiencing technical difficulties. Please try again.",
        "confidence": 0.0,
        "followups": []
    }
