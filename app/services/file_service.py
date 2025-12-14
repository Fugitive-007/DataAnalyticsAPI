from fastapi import BackgroundTasks
from typing import Dict
from pathlib import Path
from app.utils.file_utils import new_task_id, save_upload_file, task_output_paths
from app.services.processor import process_file_sync
from app.services.analysis_history import add_analysis
from app.core.config import UPLOAD_DIR

# Simple in-memory task store for demonstration. Replace with Redis/DB for prod.
TASKS: Dict[str, Dict] = {}

def save_and_start(upload_file, background_tasks: BackgroundTasks) -> str:
    task_id = new_task_id()
    save_name = f"{task_id}_{upload_file.filename}"
    dest = UPLOAD_DIR / save_name
    save_upload_file(upload_file, dest)

    # init task record
    TASKS[task_id] = {
        "task_id": task_id, 
        "status": "queued", 
        "result": None, 
        "error": None, 
        "file": str(dest),
        "filename": upload_file.filename
    }

    # schedule background processing
    background_tasks.add_task(_process_task, str(dest), task_id, upload_file.filename)
    return task_id

def _process_task(filepath: str, task_id: str, filename: str):
    TASKS[task_id]["status"] = "processing"
    try:
        result = process_file_sync(filepath, task_id)
        TASKS[task_id]["status"] = "done"
        TASKS[task_id]["result"] = result
        
        # Add to analysis history
        row_count = result.get("count", 0)
        column_count = len(result.get("columns", []))
        add_analysis(task_id, filename, row_count, column_count)
    except Exception as e:
        TASKS[task_id]["status"] = "failed"
        TASKS[task_id]["error"] = str(e)

def get_status(task_id: str):
    return TASKS.get(task_id)
