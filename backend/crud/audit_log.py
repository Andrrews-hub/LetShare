import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.models.audit_log import AuditLog


def create(
    db: Session,
    action_type: str,
    actor_device_id: Optional[int] = None,
    target_device_id: Optional[int] = None,
    reference_id: Optional[int] = None,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
) -> AuditLog:
    """Create a new audit log entry."""
    log = AuditLog(
        action_type=action_type,
        actor_device_id=actor_device_id,
        target_device_id=target_device_id,
        reference_id=reference_id,
        details=details,
        status=status,
        ip_address=ip_address
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def get_by_id(db: Session, log_id: int) -> Optional[AuditLog]:
    """Get an audit log by ID."""
    return db.query(AuditLog).filter(AuditLog.id == log_id).first()


def list_by_device(
    db: Session,
    device_id: int,
    limit: int = 100,
    offset: int = 0
) -> List[AuditLog]:
    """List audit logs for a specific device."""
    return (
        db.query(AuditLog)
        .filter(AuditLog.actor_device_id == device_id)
        .order_by(AuditLog.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def list_by_action_type(
    db: Session,
    action_type: str,
    limit: int = 100,
    offset: int = 0
) -> List[AuditLog]:
    """List audit logs by action type."""
    return (
        db.query(AuditLog)
        .filter(AuditLog.action_type == action_type)
        .order_by(AuditLog.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def list_recent(
    db: Session,
    limit: int = 100,
    offset: int = 0
) -> List[AuditLog]:
    """List recent audit logs."""
    return (
        db.query(AuditLog)
        .order_by(AuditLog.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def count_by_device(db: Session, device_id: int) -> int:
    """Count audit logs for a specific device."""
    return db.query(AuditLog).filter(AuditLog.actor_device_id == device_id).count()
