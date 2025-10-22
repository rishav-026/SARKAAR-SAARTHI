from pydantic import BaseModel, EmailStr, Field
from typing import List, Dict, Optional
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

class Scheme(BaseModel):
    id: str
    title: str
    description: str
    eligibility: str
    benefits: str
    how_to_apply: str
    required_documents: List[str]
    source_url: str
    category: str = "General"
    state: str = "All India"
    ministry: Optional[str] = None
    meta: Dict = {}
    views: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserQuery(BaseModel):
    query_id: str
    user_id: str
    query: str
    cleaned_query: str
    answer: str
    language: str
    confidence: float
    processing_time: float
    passages: List[Dict]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class User(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    phone: Optional[str] = None
    language: str = "en"
    is_active: bool = True
    is_admin: bool = False
    query_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
