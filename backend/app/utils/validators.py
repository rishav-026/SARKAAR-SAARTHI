"""
Input Validation Utilities
"""
import re
from typing import Optional
from fastapi import HTTPException, status


def validate_language_code(lang_code: str, supported_languages: list) -> str:
    """
    Validate language code
    
    Args:
        lang_code: Language code to validate
        supported_languages: List of supported language codes
    
    Returns:
        Validated language code
    
    Raises:
        HTTPException if invalid
    """
    if lang_code not in supported_languages and lang_code != "auto":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported language. Supported: {supported_languages}"
        )
    return lang_code


def validate_query_length(query: str, min_length: int = 3, max_length: int = 1000) -> str:
    """
    Validate query text length
    
    Args:
        query: Query text
        min_length: Minimum length
        max_length: Maximum length
    
    Returns:
        Validated query
    
    Raises:
        HTTPException if invalid
    """
    query = query.strip()
    
    if len(query) < min_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Query too short. Minimum {min_length} characters."
        )
    
    if len(query) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Query too long. Maximum {max_length} characters."
        )
    
    return query


def validate_file_type(filename: str, allowed_types: list) -> bool:
    """
    Validate file type by extension
    
    Args:
        filename: File name
        allowed_types: List of allowed extensions
    
    Returns:
        True if valid
    
    Raises:
        HTTPException if invalid
    """
    extension = filename.split('.')[-1].lower()
    
    if extension not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Allowed: {allowed_types}"
        )
    
    return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    # Remove path separators
    filename = filename.replace('/', '_').replace('\\', '_')
    
    # Remove special characters
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1)
        filename = name[:250] + '.' + ext
    
    return filename
