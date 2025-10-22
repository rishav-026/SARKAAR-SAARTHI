"""
Pytest Configuration and Fixtures
"""
import pytest
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_db():
    """Create test database"""
    client = AsyncIOMotorClient(settings.MONGO_URI)
    db = client["test_sarkaar_saathi"]
    
    yield db
    
    # Cleanup
    await client.drop_database("test_sarkaar_saathi")
    client.close()


@pytest.fixture
def sample_scheme():
    """Sample scheme data"""
    return {
        "id": "test-scheme",
        "title": "Test Scheme",
        "description": "A test government scheme",
        "eligibility": "All citizens",
        "benefits": "Test benefits",
        "how_to_apply": "Apply online",
        "required_documents": ["Aadhaar", "PAN"],
        "source_url": "https://example.com",
        "category": "Social Welfare",
        "state": "All India"
    }


@pytest.fixture
def sample_query():
    """Sample query data"""
    return {
        "user_id": "test_user",
        "query": "What is PM-KISAN scheme?",
        "language": "en"
    }
