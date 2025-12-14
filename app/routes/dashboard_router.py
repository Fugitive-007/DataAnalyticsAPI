from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse
from app.utils.file_utils import task_output_paths
from app.services.analysis_history import get_recent_analyses
from pathlib import Path
import json

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def main_dashboard(request: Request):
    """Main dashboard showing recent analyses and upload option"""
    recent_analyses = get_recent_analyses()
    return request.app.templates.TemplateResponse("main_dashboard.html", {
        "request": request,
        "recent_analyses": recent_analyses
    })

@router.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    """Upload page for new file analysis"""
    return request.app.templates.TemplateResponse("upload.html", {"request": request})

@router.get("/analyses/{task_id}", response_class=HTMLResponse)
async def analysis_dashboard(request: Request, task_id: str):
    """View analysis dashboard for a specific task"""
    paths = task_output_paths(task_id)
    summary_path = paths["summary"]
    if not Path(summary_path).exists():
        return request.app.templates.TemplateResponse("dashboard.html", {
            "request": request, 
            "task_id": task_id, 
            "ready": False
        })

    with open(summary_path) as f:
        summary = json.load(f)

    # Check if mean/median have data (not empty dicts)
    mean_data = summary.get('mean', {})
    median_data = summary.get('median', {})
    has_mean = mean_data and len(mean_data) > 0
    has_median = median_data and len(median_data) > 0
    
    # Format JSON strings for display in template (only if data exists)
    mean_json = json.dumps(mean_data, indent=2) if has_mean else None
    median_json = json.dumps(median_data, indent=2) if has_median else None

    # Check if chart files exist
    hist_path = paths.get("hist")
    corr_path = paths.get("corr")
    has_hist = hist_path and Path(hist_path).exists()
    has_corr = corr_path and Path(corr_path).exists()

    context = {
        "request": request,
        "task_id": task_id,
        "ready": True,
        "summary": summary,
        "mean_json": mean_json,
        "median_json": median_json,
        "has_mean": has_mean,
        "has_median": has_median,
        "hist_url": f"/api/v1/analyses/{task_id}/charts/hist" if has_hist else None,
        "corr_url": f"/api/v1/analyses/{task_id}/charts/corr" if has_corr else None,
        "has_hist": has_hist,
        "has_corr": has_corr,
    }
    return request.app.templates.TemplateResponse("dashboard.html", context)
