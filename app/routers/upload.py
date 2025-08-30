
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
import uuid
import os
import shutil
import logging

from app.models import UploadResponse
from app.config import settings
from app.services.converters import pdf_to_docx
from app.services.parser import read_docx_text, build_clauses
from app.utils.fileio import create_session_dir, save_session_data
from app.utils.clause_splitter import split_into_clauses

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/upload", response_model=UploadResponse)
async def upload_files(
    base_cp: UploadFile = File(...),
    recap: UploadFile = File(...)
):
    """Upload base CP and fixture recap files"""
    try:
        # Generate session ID
        session_id = str(uuid.uuid4())
        session_dir = create_session_dir(session_id)
        
        logger.info(f"Starting upload for session {session_id}")
        
        # Validate file sizes
        if base_cp.size > settings.max_file_size or recap.size > settings.max_file_size:
            raise HTTPException(status_code=413, detail="File too large")
        
        # Save uploaded files
        base_cp_path = os.path.join(session_dir, f"base_cp_{base_cp.filename}")
        recap_path = os.path.join(session_dir, f"recap_{recap.filename}")
        
        with open(base_cp_path, "wb") as buffer:
            shutil.copyfileobj(base_cp.file, buffer)
        
        with open(recap_path, "wb") as buffer:
            shutil.copyfileobj(recap.file, buffer)
        
        # Process base CP
        base_cp_docx_path = base_cp_path
        if base_cp.filename.lower().endswith('.pdf'):
            base_cp_docx_path = os.path.join(session_dir, "base_cp_converted.docx")
            pdf_to_docx(base_cp_path, base_cp_docx_path)
            logger.info(f"Converted base CP PDF to DOCX: {base_cp_docx_path}")
        
        # Process recap
        recap_docx_path = recap_path
        if recap.filename.lower().endswith('.pdf'):
            recap_docx_path = os.path.join(session_dir, "recap_converted.docx")
            pdf_to_docx(recap_path, recap_docx_path)
            logger.info(f"Converted recap PDF to DOCX: {recap_docx_path}")
        
        # Extract text and parse clauses
        base_cp_text = read_docx_text(base_cp_docx_path)
        base_cp_clauses = split_into_clauses(base_cp_text)
        
        recap_text = read_docx_text(recap_docx_path)
        
        # Save session data
        session_data = {
            "session_id": session_id,
            "base_cp_clauses": [clause.dict() for clause in base_cp_clauses],
            "recap_text": recap_text,
            "original_files": {
                "base_cp": base_cp_path,
                "recap": recap_path
            },
            "processed_files": {
                "base_cp_docx": base_cp_docx_path,
                "recap_docx": recap_docx_path
            }
        }
        
        save_session_data(session_id, session_data)
        
        logger.info(f"Successfully processed upload for session {session_id}")
        
        return UploadResponse(
            session_id=session_id,
            base_cp_clauses=base_cp_clauses,
            recap_text=recap_text
        )
        
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload processing failed: {str(e)}")
