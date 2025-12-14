import uuid
from app.core.config import UPLOAD_DIR, OUTPUT_DIR
from pathlib import Path

def new_task_id() -> str:
    return uuid.uuid4().hex

def save_upload_file(upload_file, dest_path: Path):
    # upload_file is Starlette UploadFile
    with dest_path.open("wb") as buffer:
        import shutil
        shutil.copyfileobj(upload_file.file, buffer)

def task_output_paths(task_id: str):
    base = OUTPUT_DIR / task_id
    base.mkdir(parents=True, exist_ok=True)
    return {
        "base": base,
        "summary": base / "summary.json",
        "hist": base / "hist.png",
        "corr": base / "corr.png",
    }
