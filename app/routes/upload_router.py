from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from app.services.file_service import save_and_start
from app.schemas.file_schema import UploadResponse

router = APIRouter()

@router.post("/api/v1/files/upload", response_model=UploadResponse, tags=["Files"])
async def upload_file(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    """
    Upload a CSV or Excel file for analysis.
    Returns task_id which can be used to track processing status.
    """
    if not file.filename.lower().endswith((".csv", ".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="Only CSV / Excel files are allowed")
    task_id = save_and_start(file, background_tasks)
    return JSONResponse({
        "task_id": task_id, 
        "message": "File uploaded. Processing started.",
        "dashboard_url": f"/analyses/{task_id}"
    })
