"""
Service to manage analysis history - stores last 5 completed analyses
"""
from typing import List, Dict, Optional
from datetime import datetime
from collections import deque
import json
from pathlib import Path
from app.core.config import BASE_DIR

# In-memory storage for last 5 analyses (can be replaced with DB in production)
ANALYSIS_HISTORY: deque = deque(maxlen=5)
HISTORY_FILE = BASE_DIR / "analysis_history.json"


class AnalysisRecord:
    """Record of a completed analysis"""
    def __init__(self, task_id: str, filename: str, timestamp: str, row_count: int, column_count: int):
        self.task_id = task_id
        self.filename = filename
        self.timestamp = timestamp
        self.row_count = row_count
        self.column_count = column_count
    
    def to_dict(self) -> Dict:
        return {
            "task_id": self.task_id,
            "filename": self.filename,
            "timestamp": self.timestamp,
            "row_count": self.row_count,
            "column_count": self.column_count
        }


def load_history():
    """Load analysis history from file if it exists"""
    global ANALYSIS_HISTORY
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, 'r') as f:
                data = json.load(f)
                ANALYSIS_HISTORY = deque([AnalysisRecord(**record) for record in data], maxlen=5)
        except Exception:
            ANALYSIS_HISTORY = deque(maxlen=5)


def save_history():
    """Save analysis history to file"""
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, 'w') as f:
        json.dump([record.to_dict() for record in ANALYSIS_HISTORY], f, indent=2)


def add_analysis(task_id: str, filename: str, row_count: int, column_count: int):
    """Add a completed analysis to history"""
    timestamp = datetime.now().isoformat()
    record = AnalysisRecord(task_id, filename, timestamp, row_count, column_count)
    ANALYSIS_HISTORY.append(record)
    save_history()


def get_recent_analyses(limit: int = 5) -> List[Dict]:
    """Get recent analyses (most recent first)"""
    return [record.to_dict() for record in reversed(ANALYSIS_HISTORY)]


# Load history on module import
load_history()

