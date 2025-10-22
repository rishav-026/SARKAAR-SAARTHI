from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException
import logging
from app.config import settings

logger = logging.getLogger(__name__)

DetectorFactory.seed = 0

def detect_language(text: str) -> str:
    try:
        if not text or len(text.strip()) < 3:
            logger.warning("Text too short for detection")
            return "en"
        
        detected_lang = detect(text)
        
        if detected_lang in settings.SUPPORTED_LANGUAGES:
            logger.info(f"Detected language: {detected_lang}")
            return detected_lang
        else:
            logger.warning(f"Detected {detected_lang} not supported, using 'en'")
            return "en"
    except LangDetectException as e:
        logger.error(f"Language detection failed: {str(e)}")
        return "en"
    except Exception as e:
        logger.error(f"Error in language detection: {str(e)}")
        return "en"
