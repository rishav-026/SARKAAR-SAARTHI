"""
PDF Document Loading and Processing
Extracts text, chunks, and indexes PDFs
"""
import fitz  # PyMuPDF
import logging
from typing import List, Dict
from io import BytesIO
from app.utils.text_chunker import chunk_text, clean_text
from app.services.embedding import embed_documents
from app.db.vector_store import add_documents
from app.db.mongo import get_database

logger = logging.getLogger(__name__)


async def ingest_pdf(
    pdf_file,
    title: str = "Untitled",
    category: str = "General",
    state: str = "All India"
) -> List[Dict]:
    """
    Ingest PDF document into the system
    
    Process:
    1. Extract text from PDF
    2. Clean and chunk text
    3. Generate embeddings
    4. Store in vector database
    5. Save metadata to MongoDB
    
    Args:
        pdf_file: File object or BytesIO
        title: Document title
        category: Scheme category
        state: Applicable state
    
    Returns:
        List of chunks with metadata
    """
    try:
        logger.info(f"Starting PDF ingestion: {title}")
        
        # Read PDF
        if hasattr(pdf_file, 'read'):
            pdf_bytes = pdf_file.read()
        else:
            pdf_bytes = pdf_file
        
        # Open PDF with PyMuPDF
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        
        logger.info(f"PDF opened: {len(doc)} pages")
        
        # Extract text from all pages
        full_text = ""
        for page_num, page in enumerate(doc, 1):
            try:
                text = page.get_text()
                full_text += f"\n[Page {page_num}]\n{text}"
            except Exception as e:
                logger.warning(f"Failed to extract page {page_num}: {str(e)}")
        
        doc.close()
        
        if not full_text.strip():
            raise ValueError("No text extracted from PDF")
        
        logger.info(f"Extracted {len(full_text)} characters from PDF")
        
        # Clean text
        cleaned_text = clean_text(full_text)
        
        # Chunk text
        chunks = chunk_text(cleaned_text)
        
        logger.info(f"Created {len(chunks)} chunks")
        
        # Prepare metadata for each chunk
        chunk_metadata = []
        for i, chunk in enumerate(chunks):
            metadata = {
                "content": chunk,
                "meta": {
                    "scheme": title,
                    "chunk_id": i,
                    "category": category,
                    "state": state,
                    "url": ""
                }
            }
            chunk_metadata.append(metadata)
        
        # Generate embeddings
        logger.info("Generating embeddings...")
        chunk_texts = [chunk for chunk in chunks]
        embeddings = embed_documents(chunk_texts)
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        # Store in vector database
        logger.info("Storing in vector database...")
        add_documents(embeddings, chunk_metadata)
        
        # Store scheme metadata in MongoDB
        db = get_database()
        scheme_doc = {
            "id": title.lower().replace(" ", "-"),
            "title": title,
            "description": chunks[0][:200] if chunks else "",
            "eligibility": "See document for details",
            "benefits": "See document for details",
            "how_to_apply": "See document for details",
            "required_documents": [],
            "source_url": "",
            "category": category,
            "state": state,
            "ministry": "",
            "meta": {
                "chunks_count": len(chunks),
                "total_chars": len(full_text)
            }
        }
        
        # Insert or update scheme
        existing = await db.schemes.find_one({"id": scheme_doc["id"]})
        if existing:
            await db.schemes.update_one(
                {"id": scheme_doc["id"]},
                {"$set": scheme_doc}
            )
            logger.info(f"Updated existing scheme: {title}")
        else:
            await db.schemes.insert_one(scheme_doc)
            logger.info(f"Created new scheme: {title}")
        
        logger.info(f"✅ PDF ingestion completed: {title}")
        
        return chunk_metadata
        
    except Exception as e:
        logger.error(f"PDF ingestion failed: {str(e)}", exc_info=True)
        raise


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from PDF file
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Extracted text
    """
    try:
        doc = fitz.open(pdf_path)
        text = ""
        
        for page in doc:
            text += page.get_text()
        
        doc.close()
        return text
        
    except Exception as e:
        logger.error(f"PDF text extraction failed: {str(e)}")
        raise
