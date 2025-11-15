from __future__ import annotations

import logging
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .routers import chat, predict, weather

logging.basicConfig(level=logging.INFO)


def create_app() -> FastAPI:
    settings = get_settings()
    fastapi_app = FastAPI(title=settings.app_name)

    # ---------------------------
    # CORS (development allowed) - ADD FIRST
    # ---------------------------
    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://localhost:5175",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
            "http://127.0.0.1:5175",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    # ---------------------------
    # BACKEND ROUTES (single prefix) - REGISTER BEFORE STATIC FILES
    # ---------------------------
    prefix = "/api"
    fastapi_app.include_router(predict.router, prefix=prefix)
    fastapi_app.include_router(chat.router, prefix=prefix)
    fastapi_app.include_router(weather.router, prefix=prefix)

    # ---------------------------
    # SERVE FRONTEND (dist folder) - MOUNT LAST
    # ---------------------------
    BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # backend/app -> backend
    FRONTEND_DIST = os.path.join(BASE_DIR, "..", "frontend", "dist")
    FRONTEND_DIST = os.path.normpath(FRONTEND_DIST)

    if os.path.isdir(FRONTEND_DIST):
        fastapi_app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
        logging.info(f"Serving frontend from: {FRONTEND_DIST}")
    else:
        logging.warning("Frontend build not found. Run: npm run build")

    return fastapi_app


# Create app instance for uvicorn
app = create_app()

# ---------------------------
# RUN DIRECTLY (python main.py)
# ---------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
