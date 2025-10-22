"""
Extract text from PDF files for ingestion
"""
import fitz  # PyMuPDF
import sys
import json
from pathlib import Path


def extract_pdf_text(pdf_path: str) -> str:
    """Extract text from PDF"""
    doc = fitz.open(pdf_path)
    text = ""
    
    for page_num, page in enumerate(doc, 1):
        text += f"\n--- Page {page_num} ---\n"
        text += page.get_text()
    
    doc.close()
    return text


def main():
    if len(sys.argv) < 2:
        print("Usage: python pdf_extract.py <pdf_file>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    if not Path(pdf_path).exists():
        print(f"File not found: {pdf_path}")
        sys.exit(1)
    
    text = extract_pdf_text(pdf_path)
    
    # Save to text file
    output_path = Path(pdf_path).with_suffix('.txt')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"Extracted text saved to: {output_path}")
    print(f"Total characters: {len(text)}")


if __name__ == "__main__":
    main()
