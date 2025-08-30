
from fastapi import APIRouter, HTTPException
import logging

from app.models import MapChangesRequest, MapChangesResponse, Clause
from app.services.ai_client import map_changes
from app.utils.fileio import load_session_data, save_session_data

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/map_changes", response_model=MapChangesResponse)
async def map_changes_endpoint(request: MapChangesRequest):
    """Map fixture recap terms to CP clauses using AI"""
    try:
        # Get data from session or request
        if request.session_id:
            session_data = load_session_data(request.session_id)
            if not session_data:
                raise HTTPException(status_code=404, detail="Session not found")
            
            base_cp_clauses = [Clause(**clause) for clause in session_data["base_cp_clauses"]]
            recap_text = session_data["recap_text"]
        else:
            if not request.base_cp_clauses or not request.recap_text:
                raise HTTPException(
                    status_code=400, 
                    detail="Either session_id or both base_cp_clauses and recap_text must be provided"
                )
            base_cp_clauses = request.base_cp_clauses
            recap_text = request.recap_text
        
        logger.info(f"Mapping changes for session {request.session_id}")
        
        # Call AI service
        mapped_changes = map_changes(base_cp_clauses, recap_text)
        
        # Save mapped changes to session if session_id provided
        if request.session_id:
            session_data = load_session_data(request.session_id)
            session_data["mapped_changes"] = [change.dict() for change in mapped_changes]
            save_session_data(request.session_id, session_data)
        
        logger.info(f"Successfully mapped {len(mapped_changes)} changes")
        
        return MapChangesResponse(mapped_changes=mapped_changes)
        
    except Exception as e:
        logger.error(f"Mapping changes failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Change mapping failed: {str(e)}")
