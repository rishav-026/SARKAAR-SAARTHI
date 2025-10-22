"""
Seed database with sample schemes
"""
import asyncio
import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from motor.motor_asyncio import AsyncIOMotorClient


async def seed_database():
    """Seed MongoDB with sample schemes"""
    
    # Load sample data
    sample_file = Path(__file__).parent.parent / "sample_data" / "schemes_sample.json"
    
    if not sample_file.exists():
        print(f"Sample file not found: {sample_file}")
        return
    
    with open(sample_file, 'r', encoding='utf-8') as f:
        schemes = json.load(f)
    
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["sarkaar-saathi"]
    
    # Clear existing schemes
    await db.schemes.delete_many({})
    
    # Insert new schemes
    if schemes:
        result = await db.schemes.insert_many(schemes)
        print(f"✅ Inserted {len(result.inserted_ids)} schemes")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(seed_database())
