"""
Test Authentication
"""
import pytest
from app.api.auth import get_password_hash, verify_password, create_access_token
from jose import jwt
from app.config import settings


def test_password_hashing():
    """Test password hashing"""
    password = "testpassword123"
    
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrongpassword", hashed)


def test_token_creation():
    """Test JWT token creation"""
    data = {"sub": "test@example.com"}
    
    token = create_access_token(data)
    
    assert isinstance(token, str)
    assert len(token) > 0
    
    # Decode and verify
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    assert payload["sub"] == "test@example.com"
    assert "exp" in payload


def test_invalid_token():
    """Test invalid token"""
    invalid_token = "invalid.token.here"
    
    with pytest.raises(Exception):
        jwt.decode(invalid_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
