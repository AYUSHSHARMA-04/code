
import os
import shutil
import subprocess
import logging
from typing import Optional

logger = logging.getLogger(__name__)

def pdf_to_docx(input_pdf: str, output_docx: str) -> None:
    """Convert PDF to DOCX with multiple fallback methods"""
    try:
        # Method 1: Try pdf2docx
        try:
            from pdf2docx import Converter
            cv = Converter(input_pdf)
            cv.convert(output_docx, start=0, end=None, layout=True)
            cv.close()
            logger.info(f"PDF converted to DOCX using pdf2docx: {output_docx}")
            return
        except Exception as e:
            logger.warning(f"pdf2docx conversion failed: {e}")
        
        # Method 2: Try LibreOffice headless
        if shutil.which('soffice'):
            try:
                cmd = [
                    'soffice', '--headless', '--convert-to', 'docx',
                    '--outdir', os.path.dirname(output_docx), input_pdf
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    # LibreOffice creates file with original name + .docx
                    base_name = os.path.splitext(os.path.basename(input_pdf))[0]
                    temp_docx = os.path.join(os.path.dirname(output_docx), f"{base_name}.docx")
                    if os.path.exists(temp_docx):
                        shutil.move(temp_docx, output_docx)
                        logger.info(f"PDF converted to DOCX using LibreOffice: {output_docx}")
                        return
            except Exception as e:
                logger.warning(f"LibreOffice conversion failed: {e}")
        
        # Method 3: Extract text and create basic DOCX
        try:
            import fitz  # PyMuPDF
            from docx import Document
            
            doc = fitz.open(input_pdf)
            text_content = ""
            for page in doc:
                text_content += page.get_text() + "\n\n"
            doc.close()
            
            # Create basic DOCX
            docx_doc = Document()
            docx_doc.add_paragraph(text_content)
            docx_doc.save(output_docx)
            
            logger.info(f"PDF converted to DOCX using text extraction: {output_docx}")
            return
            
        except Exception as e:
            logger.error(f"Text extraction conversion failed: {e}")
            raise Exception(f"All PDF conversion methods failed for {input_pdf}")
            
    except Exception as e:
        logger.error(f"PDF to DOCX conversion failed: {e}")
        raise

def docx_to_pdf(input_docx: str, output_pdf: str) -> None:
    """Convert DOCX to PDF with multiple fallback methods"""
    try:
        # Method 1: Try docx2pdf
        try:
            from docx2pdf import convert
            convert(input_docx, output_pdf)
            logger.info(f"DOCX converted to PDF using docx2pdf: {output_pdf}")
            return
        except Exception as e:
            logger.warning(f"docx2pdf conversion failed: {e}")
        
        # Method 2: Try LibreOffice headless
        if shutil.which('soffice'):
            try:
                cmd = [
                    'soffice', '--headless', '--convert-to', 'pdf',
                    '--outdir', os.path.dirname(output_pdf), input_docx
                ]
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0:
                    # LibreOffice creates file with original name + .pdf
                    base_name = os.path.splitext(os.path.basename(input_docx))[0]
                    temp_pdf = os.path.join(os.path.dirname(output_pdf), f"{base_name}.pdf")
                    if os.path.exists(temp_pdf):
                        shutil.move(temp_pdf, output_pdf)
                        logger.info(f"DOCX converted to PDF using LibreOffice: {output_pdf}")
                        return
            except Exception as e:
                logger.warning(f"LibreOffice conversion failed: {e}")
        
        # Method 3: ReportLab fallback with improved legal document formatting
        try:
            from docx import Document
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.units import inch
            import textwrap
            
            # Extract text from DOCX with structure preservation
            doc = Document(input_docx)
            
            # Create PDF with proper legal document formatting
            pdf_doc = SimpleDocTemplate(
                output_pdf,
                pagesize=letter,
                rightMargin=1*inch,
                leftMargin=1.25*inch,
                topMargin=1*inch,
                bottomMargin=1*inch
            )
            
            # Define styles for legal documents
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=14,
                spaceAfter=0.3*inch,
                alignment=1  # Center
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading1'],
                fontSize=12,
                spaceAfter=0.1*inch,
                spaceBefore=0.2*inch
            )
            
            body_style = ParagraphStyle(
                'CustomBody',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=0.1*inch,
                leftIndent=0.25*inch
            )
            
            # Build PDF content
            story = []
            
            # Add title
            story.append(Paragraph("CHARTER PARTY AGREEMENT", title_style))
            story.append(Spacer(1, 0.3*inch))
            
            # Process paragraphs
            for para in doc.paragraphs:
                text = para.text.strip()
                if not text:
                    continue
                
                # Check if it's a heading (starts with number or is all caps)
                if (text and (text[0].isdigit() or text.isupper()) and len(text) < 100):
                    story.append(Paragraph(text, heading_style))
                else:
                    # Wrap long lines for better readability
                    wrapped_text = textwrap.fill(text, width=80)
                    story.append(Paragraph(wrapped_text, body_style))
            
            # Build PDF
            pdf_doc.build(story)
            logger.info(f"DOCX converted to PDF using ReportLab with legal formatting: {output_pdf}")
            return
            
        except Exception as e:
            logger.error(f"ReportLab conversion failed: {e}")
            raise Exception(f"All DOCX to PDF conversion methods failed for {input_docx}")
            
    except Exception as e:
        logger.error(f"DOCX to PDF conversion failed: {e}")
        raise
