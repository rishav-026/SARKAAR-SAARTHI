import whisper
import tempfile
import base64
import os
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

_whisper_model = None

def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        logger.info(f"Loading Whisper model: {settings.STT_MODEL}")
        try:
            _whisper_model = whisper.load_model(settings.STT_MODEL)
            logger.info(f"✅ Whisper model loaded")
        except Exception as e:
            logger.error(f"Failed to load Whisper: {str(e)}")
            raise
    return _whisper_model

async def transcribe_audio(audio_base64: str, lang: Optional[str] = None) -> str:
    temp_file_path = None
    try:
        try:
            audio_bytes = base64.b64decode(audio_base64)
        except Exception as e:
            logger.error(f"Base64 decode failed: {str(e)}")
            raise ValueError("Invalid audio data")
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
            temp_file.write(audio_bytes)
            temp_file_path = temp_file.name
        
        model = get_whisper_model()
        
        transcribe_options = {
            "fp16": False,
            "language": None if lang == "auto" or lang is None else lang
        }
        
        result = model.transcribe(temp_file_path, **transcribe_options)
        transcribed_text = result["text"].strip()
        
        logger.info(f"✅ Transcription successful: {transcribed_text[:100]}")
        return transcribed_text
        
    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        raise Exception(f"Audio transcription failed: {str(e)}")
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception as e:
                logger.warning(f"Failed to delete temp file: {str(e)}")
