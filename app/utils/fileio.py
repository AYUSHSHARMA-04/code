
import os
import json
import logging
from typing import Dict, Any, Optional

from app.config import settings

logger = logging.getLogger(__name__)

def create_session_dir(session_id: str) -> str:
    """Create and return session directory path"""
    session_dir = os.path.join(settings.upload_dir, session_id)
    os.makedirs(session_dir, exist_ok=True)
    logger.info(f"Created session directory: {session_dir}")
    return session_dir

def save_session_data(session_id: str, data: Dict[str, Any]) -> None:
    """Save session data to JSON file"""
    try:
        session_dir = os.path.join(settings.upload_dir, session_id)
        os.makedirs(session_dir, exist_ok=True)
        
        session_file = os.path.join(session_dir, "session.json")
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"Saved session data for {session_id}")
        
    except Exception as e:
        logger.error(f"Failed to save session data: {e}")
        raise

def load_session_data(session_id: str) -> Optional[Dict[str, Any]]:
    """Load session data from JSON file"""
    try:
        session_file = os.path.join(settings.upload_dir, session_id, "session.json")
        
        if not os.path.exists(session_file):
            logger.warning(f"Session file not found: {session_file}")
            return None
        
        with open(session_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        logger.info(f"Loaded session data for {session_id}")
        return data
        
    except Exception as e:
        logger.error(f"Failed to load session data: {e}")
        return None

def safe_path(session_id: str, filename: str) -> str:
    """Generate safe file path within session directory"""
    # Remove any path traversal attempts
    safe_filename = os.path.basename(filename)
    session_dir = os.path.join(settings.upload_dir, session_id)
    return os.path.join(session_dir, safe_filename)
