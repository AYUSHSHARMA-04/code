
from pydantic import BaseModel
from typing import List, Optional, Literal
import uuid

class Clause(BaseModel):
    number: Optional[str] = None
    heading: Optional[str] = None
    text: str

class UploadResponse(BaseModel):
    session_id: str
    base_cp_clauses: List[Clause]
    recap_text: str

class ChangeItem(BaseModel):
    recap_term: str
    target_clause_number: Optional[str] = None
    target_clause_heading: Optional[str] = None
    change_type: Literal["insert", "modify", "delete"]
    proposed_text: Optional[str] = None
    temp_id: str = None
    
    def __init__(self, **data):
        if 'temp_id' not in data or data['temp_id'] is None:
            data['temp_id'] = str(uuid.uuid4())
        super().__init__(**data)

class MapChangesRequest(BaseModel):
    session_id: Optional[str] = None
    base_cp_clauses: Optional[List[Clause]] = None
    recap_text: Optional[str] = None

class MapChangesResponse(BaseModel):
    mapped_changes: List[ChangeItem]

class Decision(BaseModel):
    temp_id: Optional[str] = None
    target_clause_number: Optional[str] = None
    action: Literal["accept", "reject"]

class ExportRequest(BaseModel):
    session_id: str
    user_decisions: List[Decision]

class SummarizeRequest(BaseModel):
    session_id: str
    merged_cp_clauses: Optional[List[Clause]] = None

class SummarizeResponse(BaseModel):
    change_log: str
    final_summary: str

class ExportResponse(BaseModel):
    clean_docx_url: str
    clean_pdf_url: str
    redline_docx_url: str
    redline_pdf_url: str
