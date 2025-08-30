
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
import logging
import os

from app.models import ExportRequest, ExportResponse, Clause, ChangeItem
from app.services.merger import apply_changes
from app.services.exporter import build_docx_from_clauses, convert_docx_to_pdf
from app.utils.fileio import load_session_data, save_session_data
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/export", response_model=ExportResponse)
async def export_documents(request: ExportRequest):
    """Export clean and redline versions of the final CP"""
    try:
        # Load session data
        session_data = load_session_data(request.session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if "mapped_changes" not in session_data:
            raise HTTPException(status_code=400, detail="No mapped changes found. Run /map_changes first.")
        
        base_cp_clauses = [Clause(**clause) for clause in session_data["base_cp_clauses"]]
        mapped_changes = [ChangeItem(**change) for change in session_data["mapped_changes"]]
        
        logger.info(f"Exporting documents for session {request.session_id}")
        
        # Apply user decisions to create final versions
        clean_clauses = apply_changes(base_cp_clauses, mapped_changes, request.user_decisions, simulate_redline=False)
        redline_clauses = apply_changes(base_cp_clauses, mapped_changes, request.user_decisions, simulate_redline=True)
        
        # Create output directory
        session_dir = os.path.join(settings.upload_dir, request.session_id)
        output_dir = os.path.join(session_dir, "output")
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate DOCX files
        clean_docx_path = os.path.join(output_dir, "clean_final_cp.docx")
        redline_docx_path = os.path.join(output_dir, "redline_cp.docx")
        
        build_docx_from_clauses(clean_clauses, clean_docx_path, style='clean')
        build_docx_from_clauses(redline_clauses, redline_docx_path, style='redline')
        
        # Generate PDF files
        clean_pdf_path = os.path.join(output_dir, "clean_final_cp.pdf")
        redline_pdf_path = os.path.join(output_dir, "redline_cp.pdf")
        
        convert_docx_to_pdf(clean_docx_path, clean_pdf_path)
        convert_docx_to_pdf(redline_docx_path, redline_pdf_path)
        
        # Save export info to session
        session_data["exports"] = {
            "clean_docx": clean_docx_path,
            "clean_pdf": clean_pdf_path,
            "redline_docx": redline_docx_path,
            "redline_pdf": redline_pdf_path
        }
        save_session_data(request.session_id, session_data)
        
        logger.info(f"Successfully exported documents for session {request.session_id}")
        
        # Return file URLs (in production, these would be proper URLs)
        return ExportResponse(
            clean_docx_url=f"/api/download/{request.session_id}/clean_final_cp.docx",
            clean_pdf_url=f"/api/download/{request.session_id}/clean_final_cp.pdf",
            redline_docx_url=f"/api/download/{request.session_id}/redline_cp.docx",
            redline_pdf_url=f"/api/download/{request.session_id}/redline_cp.pdf"
        )
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@router.get("/download/{session_id}/{filename}")
async def download_file(session_id: str, filename: str):
    """Download exported files"""
    try:
        # Validate filename to prevent path traversal
        allowed_files = [
            "clean_final_cp.docx",
            "clean_final_cp.pdf", 
            "redline_cp.docx",
            "redline_cp.pdf"
        ]
        
        if filename not in allowed_files:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Construct file path
        file_path = os.path.join(settings.upload_dir, session_id, "output", filename)
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Return file response
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document" if filename.endswith('.docx') else "application/pdf"
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type=media_type
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")
