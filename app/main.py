from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routes.upload_router import router as upload_router
from app.routes.analytics_router import router as analytics_router
from app.routes.dashboard_router import router as dashboard_router

app = FastAPI(title="Data Analytics API (Enterprise Structure)")

# Static & templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.templates = Jinja2Templates(directory="app/templates")

# Routers
# Note: Routes already include full paths (e.g., /api/v1/...), so no additional prefix needed
app.include_router(upload_router, tags=["Files"])
app.include_router(analytics_router, tags=["Analyses"])
app.include_router(dashboard_router, tags=["Dashboard"])
