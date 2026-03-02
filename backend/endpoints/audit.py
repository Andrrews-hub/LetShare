import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.core.deps import get_db
from backend.schema.audit import AuditLogOut, AuditLogListOut, AuditLogFilter
from backend.service import audit_service

router = APIRouter()


@router.get("/logs", response_model=AuditLogListOut)
def get_audit_logs(
    device_id: int = Query(None, description="Filter by device ID"),
    action_type: str = Query(None, description="Filter by action type"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get audit logs with optional filters."""
    if device_id:
        logs = audit_service.get_device_logs(db, device_id, limit, offset)
        total = len(logs)  # Note: In production, use count query
    elif action_type:
        logs = audit_service.get_logs_by_type(db, action_type, limit, offset)
        total = len(logs)
    else:
        logs = audit_service.get_recent_logs(db, limit, offset)
        total = len(logs)

    return {
        "logs": logs,
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.get("/logs/device/{device_id}", response_model=list[AuditLogOut])
def get_device_audit_logs(
    device_id: int,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get audit logs for a specific device."""
    return audit_service.get_device_logs(db, device_id, limit, offset)


@router.get("/logs/type/{action_type}", response_model=list[AuditLogOut])
def get_audit_logs_by_type(
    action_type: str,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get audit logs by action type."""
    return audit_service.get_logs_by_type(db, action_type, limit, offset)
