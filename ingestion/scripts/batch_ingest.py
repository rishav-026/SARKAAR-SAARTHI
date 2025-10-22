"""
Batch PDF Ingestion Script
Processes multiple PDF files and ingests them into the system
"""
import asyncio
import sys
from pathlib import Path
import logging
from typing import List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.utils.pdf_loader import ingest_pdf
from app.db.mongo import connect_to_mongo, close_mongo_connection
from app.db.vector_store import initialize_vector_store

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def batch_ingest_pdfs(pdf_directory: str, category: str = "General", state: str = "All India"):
    """
    Batch ingest all PDFs from a directory
    
    Args:
        pdf_directory: Path to directory containing PDF files
        category: Default category for schemes
        state: Default state for schemes
    """
    pdf_dir = Path(pdf_directory)
    
    if not pdf_dir.exists():
        logger.error(f"Directory not found: {pdf_directory}")
        return
    
    # Get all PDF files
    pdf_files = list(pdf_dir.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"No PDF files found in: {pdf_directory}")
        return
    
    logger.info(f"Found {len(pdf_files)} PDF files to process")
    
    # Connect to database
    await connect_to_mongo()
    initialize_vector_store()
    
    # Process each PDF
    successful = 0
    failed = 0
    
    for pdf_file in pdf_files:
        try:
            logger.info(f"\nProcessing: {pdf_file.name}")
            
            # Use filename as title (remove extension)
            title = pdf_file.stem.replace("_", " ").replace("-", " ").title()
            
            # Ingest PDF
            with open(pdf_file, 'rb') as f:
                chunks = await ingest_pdf(
                    pdf_file=f,
                    title=title,
                    category=category,
                    state=state
                )
            
            logger.info(f"✅ Successfully ingested: {title} ({len(chunks)} chunks)")
            successful += 1
            
        except Exception as e:
            logger.error(f"❌ Failed to ingest {pdf_file.name}: {str(e)}")
            failed += 1
    
    # Close connections
    await close_mongo_connection()
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("BATCH INGESTION SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Total PDFs: {len(pdf_files)}")
    logger.info(f"Successful: {successful}")
    logger.info(f"Failed: {failed}")
    logger.info("=" * 60)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python batch_ingest.py <pdf_directory> [category] [state]")
        print("\nExample:")
        print("  python batch_ingest.py ./pdfs Agriculture 'All India'")
        sys.exit(1)
    
    pdf_directory = sys.argv[1]
    category = sys.argv[2] if len(sys.argv) > 2 else "General"
    state = sys.argv[3] if len(sys.argv) > 3 else "All India"
    
    logger.info("Starting batch PDF ingestion...")
    logger.info(f"Directory: {pdf_directory}")
    logger.info(f"Category: {category}")
    logger.info(f"State: {state}")
    
    asyncio.run(batch_ingest_pdfs(pdf_directory, category, state))


if __name__ == "__main__":
    main()
