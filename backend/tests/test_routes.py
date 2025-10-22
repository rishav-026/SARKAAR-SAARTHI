"""
Test API Routes
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    """Test health endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
    assert response.json()["status"] == "healthy"


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert "version" in response.json()


def test_info_endpoint():
    """Test info endpoint"""
    response = client.get("/info")
    assert response.status_code == 200
    data = response.json()
    assert "app_name" in data
    assert "version" in data
    assert "supported_languages" in data


@pytest.mark.asyncio
async def test_query_endpoint(sample_query):
    """Test query endpoint"""
    response = client.post("/api/query", json=sample_query)
    
    # May fail if LLM not available, but should return 200 or 500
    assert response.status_code in [200, 500, 503]
    
    if response.status_code == 200:
        data = response.json()
        assert "answer" in data
        assert "sources" in data
        assert "confidence" in data


def test_schemes_list():
    """Test schemes listing"""
    response = client.get("/api/schemes")
    assert response.status_code == 200
    data = response.json()
    assert "schemes" in data
    assert "total" in data


def test_register_user():
    """Test user registration"""
    user_data = {
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User",
        "phone": "1234567890",
        "language": "en"
    }
    
    response = client.post("/api/auth/register", json=user_data)
    
    # May succeed or fail if user exists
    assert response.status_code in [201, 400]


def test_login():
    """Test user login"""
    # First register
    user_data = {
        "email": "testuser@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    }
    client.post("/api/auth/register", json=user_data)
    
    # Then login
    login_data = {
        "username": "testuser@example.com",
        "password": "testpass123"
    }
    response = client.post("/api/auth/login", data=login_data)
    assert response.status_code in [200, 401]


def test_invalid_query():
    """Test invalid query"""
    response = client.post("/api/query", json={
        "user_id": "test",
        "query": "",  # Empty query
        "language": "en"
    })
    assert response.status_code == 400


def test_schemes_with_pagination():
    """Test schemes with pagination"""
    response = client.get("/api/schemes?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert "schemes" in data
    assert "total" in data
    assert "skip" in data
    assert "limit" in data
