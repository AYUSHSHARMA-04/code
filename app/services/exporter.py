
import logging
from typing import List
from docx import Document
from docx.shared import RGBColor
from docx.enum.text import WD_COLOR_INDEX

from app.models import Clause
from app.services.converters import docx_to_pdf

logger = logging.getLogger(__name__)

def build_docx_from_clauses(clauses: List[Clause], output_path: str, style: str = 'clean') -> None:
    """Build DOCX document from clauses with optional redline styling"""
    try:
        doc = Document()
        
        # Set document margins for legal document formatting
        sections = doc.sections
        for section in sections:
            section.top_margin = 914400  # 1 inch
            section.bottom_margin = 914400  # 1 inch
            section.left_margin = 1143000  # 1.25 inches
            section.right_margin = 914400  # 1 inch
        
        # Add title with proper legal document formatting
        title = doc.add_heading('CHARTER PARTY AGREEMENT', 0)
        title.alignment = 1  # Center alignment
        
        # Add spacing after title
        doc.add_paragraph()
        
        for clause in clauses:
            # Add clause heading with proper numbering
            if clause.heading:
                heading_text = f"{clause.number}. {clause.heading}" if clause.number else clause.heading
                heading = doc.add_heading(heading_text, level=1)
                heading.style.font.size = 914400  # 12pt
                heading.style.font.bold = True
            
            # Add clause text with proper legal formatting
            paragraph = doc.add_paragraph()
            paragraph.style.font.size = 838200  # 11pt
            paragraph.alignment = 0  # Left alignment
            paragraph.space_after = 152400  # 6pt after
            
            if style == 'redline' and ('[DELETED:' in clause.text or '[INSERTED:' in clause.text):
                # Parse redline markup with proper legal document formatting
                text = clause.text
                
                # Process text with multiple markup types
                current_pos = 0
                
                while current_pos < len(text):
                    # Find next markup
                    deleted_pos = text.find('[DELETED:', current_pos)
                    inserted_pos = text.find('[INSERTED:', current_pos)
                    
                    # Determine which comes first
                    next_markup = min([pos for pos in [deleted_pos, inserted_pos] if pos >= 0] or [len(text)])
                    
                    # Add text before markup
                    if next_markup > current_pos:
                        run = paragraph.add_run(text[current_pos:next_markup])
                        run.font.size = 838200  # 11pt
                    
                    if next_markup == len(text):
                        break
                    
                    # Handle deletion markup
                    if next_markup == deleted_pos:
                        end = text.find(']', deleted_pos) + 1
                        deleted_text = text[deleted_pos+9:end-1]  # Remove [DELETED: and ]
                        deleted_run = paragraph.add_run(deleted_text)
                        deleted_run.font.strike = True
                        deleted_run.font.color.rgb = RGBColor(220, 20, 60)  # Crimson
                        deleted_run.font.size = 838200  # 11pt
                        current_pos = end
                    
                    # Handle insertion markup
                    elif next_markup == inserted_pos:
                        end = text.find(']', inserted_pos) + 1
                        inserted_text = text[inserted_pos+10:end-1]  # Remove [INSERTED: and ]
                        inserted_run = paragraph.add_run(inserted_text)
                        inserted_run.underline = True
                        inserted_run.font.color.rgb = RGBColor(0, 100, 200)  # Professional blue
                        inserted_run.font.size = 838200  # 11pt
                        inserted_run.font.bold = True
                        current_pos = end
            else:
                # Clean text without markup - preserve legal content structure
                clean_text = clause.text
                if '[DELETED:' in clean_text or '[INSERTED:' in clean_text:
                    # Remove markup for clean version while preserving spacing
                    import re
                    clean_text = re.sub(r'\[DELETED:.*?\]', '', clean_text)
                    clean_text = re.sub(r'\[INSERTED:(.*?)\]', r'\1', clean_text)
                    # Clean up extra spaces
                    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
                
                # Add formatted text run
                run = paragraph.add_run(clean_text)
                run.font.size = 838200  # 11pt
            
            # Add proper spacing between clauses for legal documents
            spacing_para = doc.add_paragraph()
            spacing_para.space_after = 304800  # 12pt after
        
        # Save document
        doc.save(output_path)
        logger.info(f"Successfully created {style} DOCX: {output_path}")
        
    except Exception as e:
        logger.error(f"Failed to build DOCX: {e}")
        raise

def convert_docx_to_pdf(docx_path: str, pdf_path: str) -> None:
    """Convert DOCX to PDF using the converters service"""
    try:
        docx_to_pdf(docx_path, pdf_path)
        logger.info(f"Successfully converted DOCX to PDF: {pdf_path}")
    except Exception as e:
        logger.error(f"Failed to convert DOCX to PDF: {e}")
        raise
