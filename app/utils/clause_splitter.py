
import re
import logging
from typing import List

from app.models import Clause

logger = logging.getLogger(__name__)

def split_into_clauses(text: str) -> List[Clause]:
    """Split document text into numbered clauses"""
    try:
        clauses = []
        lines = text.split('\n')
        
        current_clause = None
        clause_number_pattern = r'^(\d+(?:\.\d+)*)[)\.\- ]'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line starts with clause number
            match = re.match(clause_number_pattern, line)
            
            if match:
                # Save previous clause
                if current_clause:
                    clauses.append(current_clause)
                
                # Start new clause
                clause_number = match.group(1)
                heading_text = line[match.end():].strip()
                
                # Extract heading (usually the first part before any detailed text)
                heading_parts = heading_text.split('.', 1)
                heading = heading_parts[0].strip() if heading_parts else heading_text
                
                current_clause = Clause(
                    number=clause_number,
                    heading=heading if heading else None,
                    text=""
                )
                
                # Add remaining text to clause content
                if len(heading_parts) > 1:
                    current_clause.text = heading_parts[1].strip()
            
            elif current_clause:
                # Add line to current clause
                if current_clause.text:
                    current_clause.text += " " + line
                else:
                    current_clause.text = line
            
            else:
                # Text before first numbered clause - create preamble
                if not clauses:
                    preamble = Clause(
                        number=None,
                        heading="Preamble",
                        text=line
                    )
                    clauses.append(preamble)
                else:
                    # Add to last clause if no current clause
                    if clauses:
                        clauses[-1].text += " " + line
        
        # Don't forget the last clause
        if current_clause:
            clauses.append(current_clause)
        
        # Clean up clause texts
        for clause in clauses:
            clause.text = clause.text.strip()
        
        logger.info(f"Split text into {len(clauses)} clauses")
        return clauses
        
    except Exception as e:
        logger.error(f"Failed to split clauses: {e}")
        raise
