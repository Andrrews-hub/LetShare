import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import Optional, List
from sqlalchemy.orm import Session
from backend.crud import audit_log as audit_crud


def log_action(
    db: Session,
    action_type: str,
    actor_device_id: Optional[int] = None,
    target_device_id: Optional[int] = None,
    reference_id: Optional[int] = None,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
):
    """Log an action to the audit log."""
    return audit_crud.create(
        db=db,
        action_type=action_type,
        actor_device_id=actor_device_id,
        target_device_id=target_device_id,
        reference_id=reference_id,
        details=details,
        status=status,
        ip_address=ip_address
    )


def log_transfer(
    db: Session,
    sender_device_id: int,
    receiver_device_id: int,
    transfer_id: int,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
):
    """Log a transfer action."""
    return log_action(
        db=db,
        action_type="transfer",
        actor_device_id=sender_device_id,
        target_device_id=receiver_device_id,
        reference_id=transfer_id,
        details=details,
        status=status,
        ip_address=ip_address
    )


def log_pairing(
    db: Session,
    requester_device_id: int,
    receiver_device_id: int,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
):
    """Log a pairing action."""
    return log_action(
        db=db,
        action_type="pairing",
        actor_device_id=requester_device_id,
        target_device_id=receiver_device_id,
        details=details,
        status=status,
        ip_address=ip_address
    )


def log_share(
    db: Session,
    owner_device_id: int,
    share_id: int,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
):
    """Log a share action."""
    return log_action(
        db=db,
        action_type="share",
        actor_device_id=owner_device_id,
        reference_id=share_id,
        details=details,
        status=status,
        ip_address=ip_address
    )


def log_auth(
    db: Session,
    device_id: int,
    details: str = "",
    status: str = "success",
    ip_address: str = ""
):
    """Log an authentication action."""
    return log_action(
        db=db,
        action_type="auth",
        actor_device_id=device_id,
        details=details,
        status=status,
        ip_address=ip_address
    )


def get_device_logs(
    db: Session,
    device_id: int,
    limit: int = 100,
    offset: int = 0
) -> List:
    """Get audit logs for a specific device."""
    return audit_crud.list_by_device(
        db=db,
        device_id=device_id,
        limit=limit,
        offset=offset
    )


def get_logs_by_type(
    db: Session,
    action_type: str,
    limit: int = 100,
    offset: int = 0
) -> List:
    """Get audit logs by action type."""
    return audit_crud.list_by_action_type(
        db=db,
        action_type=action_type,
        limit=limit,
        offset=offset
    )


def get_recent_logs(
    db: Session,
    limit: int = 100,
    offset: int = 0
) -> List:
    """Get recent audit logs."""
    return audit_crud.list_recent(
        db=db,
        limit=limit,
        offset=offset
    )
