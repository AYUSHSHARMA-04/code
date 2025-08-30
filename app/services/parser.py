
import logging
from typing import List
from docx import Document

logger = logging.getLogger(__name__)

def read_docx_text(docx_path: str) -> str:
    """Extract text from DOCX file"""
    try:
        doc = Document(docx_path)
        text_content = ""
        
        for paragraph in doc.paragraphs:
            text_content += paragraph.text + "\n"
        
        logger.info(f"Successfully extracted text from DOCX: {len(text_content)} characters")
        return text_content
        
    except Exception as e:
        logger.error(f"Failed to read DOCX text: {e}")
        raise

def build_clauses(text: str) -> List[dict]:
    """Build structured clauses from text - basic implementation"""
    # This is a simplified version - the actual implementation
    # would be in utils/clause_splitter.py
    lines = text.split('\n')
    clauses = []
    current_clause = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Simple clause detection - would be more sophisticated in practice
        if line and (line[0].isdigit() or line.startswith('Article') or line.startswith('Clause')):
            if current_clause:
                clauses.append(current_clause)
            current_clause = {
                "number": None,
                "heading": line,
                "text": ""
            }
        elif current_clause:
            current_clause["text"] += line + " "
    
    if current_clause:
        clauses.append(current_clause)
    
    return clauses
