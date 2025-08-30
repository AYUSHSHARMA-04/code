
import logging
from typing import List, Optional
from copy import deepcopy

from app.models import Clause, ChangeItem, Decision

logger = logging.getLogger(__name__)

def apply_changes(
    base_clauses: List[Clause], 
    mapped_changes: List[ChangeItem], 
    user_decisions: Optional[List[Decision]] = None,
    simulate_redline: bool = False
) -> List[Clause]:
    """Apply mapped changes to base clauses based on user decisions"""
    
    # Create decision lookup
    decisions = {}
    if user_decisions:
        for decision in user_decisions:
            key = decision.temp_id or decision.target_clause_number
            decisions[key] = decision.action
    
    # Start with copy of base clauses
    result_clauses = deepcopy(base_clauses)
    
    # Track clause numbers for insertions
    max_clause_num = len(result_clauses)
    
    for change in mapped_changes:
        # Get user decision (default to accept if no decisions provided)
        decision_key = change.temp_id
        action = decisions.get(decision_key, "accept")
        
        if action == "reject":
            continue
        
        try:
            if change.change_type == "modify":
                # Find target clause and modify
                target_clause = find_clause_by_number(result_clauses, change.target_clause_number)
                if target_clause and change.proposed_text:
                    if simulate_redline:
                        # Mark original text as deleted and new text as inserted
                        target_clause.text = f"[DELETED: {target_clause.text}] [INSERTED: {change.proposed_text}]"
                    else:
                        target_clause.text = change.proposed_text
                    
            elif change.change_type == "insert":
                # Insert new clause
                if change.proposed_text:
                    new_clause = Clause(
                        number=f"Rider {max_clause_num + 1}",
                        heading=change.recap_term,
                        text=change.proposed_text if not simulate_redline else f"[INSERTED: {change.proposed_text}]"
                    )
                    result_clauses.append(new_clause)
                    max_clause_num += 1
                    
            elif change.change_type == "delete":
                # Mark clause for deletion
                target_clause = find_clause_by_number(result_clauses, change.target_clause_number)
                if target_clause:
                    if simulate_redline:
                        target_clause.text = f"[DELETED: {target_clause.text}]"
                    else:
                        # Remove clause
                        result_clauses = [c for c in result_clauses if c != target_clause]
        
        except Exception as e:
            logger.warning(f"Failed to apply change {change.temp_id}: {e}")
            continue
    
    logger.info(f"Applied changes, resulting in {len(result_clauses)} clauses")
    return result_clauses

def find_clause_by_number(clauses: List[Clause], clause_number: Optional[str]) -> Optional[Clause]:
    """Find clause by number"""
    if not clause_number:
        return None
    
    for clause in clauses:
        if clause.number == clause_number:
            return clause
    
    return None
