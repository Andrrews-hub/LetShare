import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.core.deps import get_db

router = APIRouter()

@router.get("/")
def root():
    return {
        "name": "LAN Share API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }

@router.get("/health")
def health(db: Session = Depends(get_db)):
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "db": "up" if db_ok else "down",
    }