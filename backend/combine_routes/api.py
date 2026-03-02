import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter
from backend.endpoints.health import router as health
from backend.endpoints.discovery import router as discovery
from backend.endpoints.pairing import router as pairing
from backend.endpoints.transfers import router as transfers
from backend.endpoints.chunks import router as chunks
from backend.endpoints.notifications import router as notifications
from backend.endpoints.audit import router as audit
from backend.endpoints.auth import router as auth
from backend.endpoints.files import router as files
from backend.endpoints.shares import router as shares

api_router = APIRouter()
api_router.include_router(health, tags=["Health"])
api_router.include_router(auth, prefix="/auth", tags=["Auth"])
api_router.include_router(discovery, prefix="/discovery", tags=["Discovery"])
api_router.include_router(pairing, prefix="/pairing", tags=["Pairing"])
api_router.include_router(transfers, prefix="/transfers", tags=["Transfers"])
api_router.include_router(chunks, prefix="/chunks", tags=["Chunks"])
api_router.include_router(notifications, prefix="/notifications", tags=["Notifications"])
api_router.include_router(audit, prefix="/audit", tags=["Audit"])
api_router.include_router(files, prefix="/files", tags=["Files"])
api_router.include_router(shares, prefix="/shares", tags=["Shares"])
