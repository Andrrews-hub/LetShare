import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.orm import Session
from backend.core.logging import setup_logging
from backend.core.middleware import register_middleware
from backend.combine_routes.api import api_router
from backend.db.__init__ import init_db
from backend.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    setup_logging(settings.ENV)

    app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

    @app.get("/")
    def root():
        return {
            "name": "LAN Share API",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/api/v1/health"
        }

    register_middleware(app)
    app.include_router(api_router, prefix="/api/v1")

    return app

# Create app instance for uvicorn to import
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level="info",
        access_log=True,
    )


