from pydantic import BaseModel
from typing import Optional, Dict, Any

class TaskResult(BaseModel):
    mean: Optional[Dict[str, Any]] = None
    median: Optional[Dict[str, Any]] = None
    count: Optional[int] = None
    columns: Optional[list] = None

class TaskInfo(BaseModel):
    task_id: str
    status: str
    result: Optional[TaskResult] = None
    error: Optional[str] = None
