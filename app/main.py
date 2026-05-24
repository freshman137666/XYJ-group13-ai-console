from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import api_router
from app.config import get_settings
from app.web.routes import web_router


settings = get_settings()
APP_DIR = Path(__file__).resolve().parent

app = FastAPI(title=settings.app_name)
app.include_router(web_router)
app.include_router(api_router, prefix="/api")
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
