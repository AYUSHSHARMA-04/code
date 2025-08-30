
import google.generativeai as genai
import json
import logging
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential

from app.models import Clause, ChangeItem
from app.config import settings

logger = logging.getLogger(__name__)

# Configure Gemini
if settings.google_api_key:
    genai.configure(api_key=settings.google_api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
else:
    logger.warning("GOOGLE_API_KEY not configured - AI features will not work")
    model = None

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def map_changes(base_cp_clauses: List[Clause], recap_text: str) -> List[ChangeItem]:
    """Map fixture recap terms to CP clauses using AI"""
    if not model:
        raise Exception("Google AI not configured - missing GOOGLE_API_KEY")
    
    try:
        # Prepare clauses text for AI
        clauses_text = ""
        for i, clause in enumerate(base_cp_clauses):
            clauses_text += f"Clause {clause.number or i+1}: {clause.heading or 'No heading'}\n{clause.text}\n\n"
        
        # System prompt for mapping
        system_prompt = """You are a legal contract assistant for Charter Party (shipping) agreements. 
        
Your task is to extract key commercial terms from the fixture recap and map them to the most relevant Base CP clauses.

For each term in the recap:
- If it's a new term not covered in the base CP, mark as "insert"
- If it changes an existing clause, mark as "modify" and provide the full proposed updated clause text
- If it removes content, mark as "delete"

Extract these key terms: freight rates, laycan dates, demurrage rates, ports (load/discharge), cargo details, quantity, loading/discharge rates, NOR (Notice of Readiness), force majeure, additional riders, etc.

Output must be valid JSON with this exact schema:
{
  "mapped_changes": [
    {
      "recap_term": "description of the term from recap",
      "target_clause_number": "5.1" or null,
      "target_clause_heading": "Freight" or null,
      "change_type": "modify|insert|delete",
      "proposed_text": "full proposed clause text for modify/insert, null for delete"
    }
  ]
}

Be precise and legally coherent. Preserve legal meaning and structure."""

        user_prompt = f"""BASE CP CLAUSES:
{clauses_text}

FIXTURE RECAP:
{recap_text}

Map the recap terms to appropriate CP clauses and output the JSON response."""

        # Call Gemini
        response = model.generate_content(f"{system_prompt}\n\n{user_prompt}")
        response_text = response.text
        
        logger.info(f"AI response received: {len(response_text)} characters")
        
        # Extract JSON from response
        try:
            # Try to find JSON in the response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in response")
            
            json_text = response_text[start_idx:end_idx]
            result = json.loads(json_text)
            
            # Convert to ChangeItem objects
            change_items = []
            for change_data in result.get("mapped_changes", []):
                change_items.append(ChangeItem(**change_data))
            
            logger.info(f"Successfully mapped {len(change_items)} changes")
            return change_items
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.error(f"Response text: {response_text}")
            raise Exception("AI returned invalid JSON response")
    
    except Exception as e:
        logger.error(f"AI mapping failed: {e}")
        raise

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def summarize_changes(base_cp_clauses: List[Clause], recap_text: str, merged_cp_clauses: List[Clause]) -> Dict[str, str]:
    """Generate change log and business summary using AI"""
    if not model:
        raise Exception("Google AI not configured - missing GOOGLE_API_KEY")
    
    try:
        # Prepare content for AI
        base_text = "\n".join([f"{c.number or 'N/A'}: {c.text}" for c in base_cp_clauses])
        merged_text = "\n".join([f"{c.number or 'N/A'}: {c.text}" for c in merged_cp_clauses])
        
        system_prompt = """You are a legal contract assistant. Your task is to:
1. Compare the Base CP with the merged draft and summarize all changes
2. Provide a business-facing summary of the final CP terms

Output must be valid JSON with this exact schema:
{
  "change_log": "Bullet point summary of all changes made",
  "final_summary": "Business-facing summary of key final CP terms (concise, no legalese)"
}

Focus on commercial terms like freight, ports, dates, rates, cargo, etc."""

        user_prompt = f"""ORIGINAL BASE CP:
{base_text}

FIXTURE RECAP:
{recap_text}

FINAL MERGED CP:
{merged_text}

Provide the change log and business summary in JSON format."""

        # Call Gemini
        response = model.generate_content(f"{system_prompt}\n\n{user_prompt}")
        response_text = response.text
        
        # Extract JSON from response
        try:
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in response")
            
            json_text = response_text[start_idx:end_idx]
            result = json.loads(json_text)
            
            logger.info("Successfully generated change summary")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.error(f"Response text: {response_text}")
            raise Exception("AI returned invalid JSON response")
    
    except Exception as e:
        logger.error(f"AI summarization failed: {e}")
        raise
