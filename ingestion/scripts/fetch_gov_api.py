"""
Fetch Government Scheme Data from APIs
"""
import requests
import json
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Example government data API endpoints
GOV_API_URLS = [
    "https://api.data.gov.in/resource/some-endpoint",  # Replace with actual API
]


def fetch_schemes() -> List[Dict]:
    """
    Fetch schemes from government APIs
    
    Returns:
        List of scheme dictionaries
    """
    schemes = []
    
    for url in GOV_API_URLS:
        try:
            logger.info(f"Fetching from: {url}")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            # Process and standardize data
            if isinstance(data, list):
                schemes.extend(data)
            elif isinstance(data, dict) and 'records' in data:
                schemes.extend(data['records'])
            
            logger.info(f"Fetched {len(schemes)} schemes")
            
        except Exception as e:
            logger.error(f"Failed to fetch from {url}: {str(e)}")
    
    return schemes


def save_schemes(schemes: List[Dict], output_file: str):
    """Save schemes to JSON file"""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(schemes, f, indent=2, ensure_ascii=False)
    logger.info(f"Saved {len(schemes)} schemes to {output_file}")


if __name__ == "__main__":
    schemes = fetch_schemes()
    save_schemes(schemes, "ingestion/sample_data/schemes_sample.json")
