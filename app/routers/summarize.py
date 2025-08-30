
from fastapi import APIRouter, HTTPException
import logging

from app.models import SummarizeRequest, SummarizeResponse, Clause
from app.services.ai_client import summarize_changes
from app.services.merger import apply_changes
from app.utils.fileio import load_session_data, save_session_data

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_endpoint(request: SummarizeRequest):
    """Generate change log and business summary"""
    try:
        # Load session data
        session_data = load_session_data(request.session_id)
        if not session_data:
            raise HTTPException(status_code=404, detail="Session not found")
        
        base_cp_clauses = [Clause(**clause) for clause in session_data["base_cp_clauses"]]
        recap_text = session_data["recap_text"]
        
        # Get merged clauses
        if request.merged_cp_clauses:
            merged_cp_clauses = request.merged_cp_clauses
        else:
            # Auto-merge with default "accept all" for preview
            if "mapped_changes" not in session_data:
                raise HTTPException(status_code=400, detail="No mapped changes found. Run /map_changes first.")
            
            from app.models import ChangeItem
            mapped_changes = [ChangeItem(**change) for change in session_data["mapped_changes"]]
            merged_cp_clauses = apply_changes(base_cp_clauses, mapped_changes, user_decisions=None)
        
        logger.info(f"Summarizing changes for session {request.session_id}")
        
        # Call AI service
        summary_result = summarize_changes(base_cp_clauses, recap_text, merged_cp_clauses)
        
        # Save summary to session
        session_data["summary"] = summary_result
        save_session_data(request.session_id, session_data)
        
        logger.info(f"Successfully generated summary for session {request.session_id}")
        
        return SummarizeResponse(
            change_log=summary_result["change_log"],
            final_summary=summary_result["final_summary"]
        )
        
    except Exception as e:
        logger.error(f"Summarization failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")
