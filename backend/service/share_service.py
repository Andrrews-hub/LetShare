import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.crud import share_link as share_crud
from backend.crud import file_record as file_crud
from backend.crud import device as device_crud
from backend.crud import audit_log as audit_crud
from backend.service import crypto_service


def create_share_link(
    db: Session,
    owner_device_id: int,
    file_record_id: int,
    transfer_id: Optional[int] = None,
    allow_download: bool = True,
    allow_upload: bool = False,
    password: Optional[str] = None,
    expires_at: Optional[datetime] = None,
    max_accesses: Optional[int] = None,
    title: str = ""
) -> dict:
    """Create a new share link."""
    # Verify device exists
    device = device_crud.get_by_device_id(db, owner_device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Verify file record exists
    file_rec = file_crud.get_by_id(db, file_record_id)
    if not file_rec:
        raise HTTPException(status_code=404, detail="File record not found")

    # Generate token
    token = crypto_service.generate_share_token()

    # Hash password if provided
    password_hash = ""
    if password:
        password_hash = crypto_service.hash_password(password)

    # Create share link
    share_link = share_crud.create(
        db=db,
        token=token,
        owner_device_id=owner_device_id,
        file_record_id=file_record_id,
        transfer_id=transfer_id,
        allow_download=allow_download,
        allow_upload=allow_upload,
        password_hash=password_hash,
        expires_at=expires_at,
        max_accesses=max_accesses,
        title=title
    )

    # Log the action
    audit_crud.create(
        db=db,
        action_type="share",
        actor_device_id=owner_device_id,
        reference_id=share_link.id,
        details=f"Created share link for file: {file_rec.filename}",
        status="success"
    )

    return {
        "id": share_link.id,
        "token": share_link.token,
        "title": share_link.title,
        "expires_at": share_link.expires_at,
        "allow_download": share_link.allow_download,
        "allow_upload": share_link.allow_upload,
        "created_at": share_link.created_at
    }


def access_share_link(
    db: Session,
    token: str,
    password: Optional[str] = None,
    ip_address: str = ""
) -> dict:
    """Access a share link."""
    # Get active share link
    share_link = share_crud.get_active_by_token(db, token)
    if not share_link:
        raise HTTPException(status_code=404, detail="Share link not found or expired")

    # Check password if required
    if share_link.password_hash and not password:
        raise HTTPException(status_code=401, detail="Password required")

    if share_link.password_hash and password:
        if not crypto_service.verify_password(password, share_link.password_hash):
            raise HTTPException(status_code=401, detail="Invalid password")

    # Increment access count
    share_crud.increment_access(db, share_link.id)

    # Get file record
    file_rec = file_crud.get_by_id(db, share_link.file_record_id)
    if not file_rec:
        raise HTTPException(status_code=404, detail="File record not found")

    # Log the access
    audit_crud.create(
        db=db,
        action_type="share",
        actor_device_id=share_link.owner_device_id,
        reference_id=share_link.id,
        details=f"Share link accessed for file: {file_rec.filename}",
        status="success",
        ip_address=ip_address
    )

    return {
        "share_id": share_link.id,
        "file_record_id": file_rec.id,
        "filename": file_rec.filename,
        "mime_type": file_rec.mime_type,
        "size_bytes": file_rec.size_bytes,
        "allow_download": share_link.allow_download,
        "allow_upload": share_link.allow_upload,
        "owner_device_id": share_link.owner_device_id
    }


def list_share_links(
    db: Session,
    owner_device_id: int,
    limit: int = 100,
    offset: int = 0
) -> dict:
    """List share links for a device."""
    links = share_crud.get_by_owner(db, owner_device_id, limit, offset)
    total = share_crud.count_by_owner(db, owner_device_id)

    return {
        "links": links,
        "total": total,
        "limit": limit,
        "offset": offset
    }


def deactivate_share_link(
    db: Session,
    owner_device_id: int,
    share_id: int
) -> dict:
    """Deactivate a share link."""
    share_link = share_crud.get_by_id(db, share_id)
    if not share_link:
        raise HTTPException(status_code=404, detail="Share link not found")

    if share_link.owner_device_id != owner_device_id:
        raise HTTPException(status_code=403, detail="Not authorized to deactivate this share link")

    share_crud.deactivate(db, share_id)

    return {"status": "ok", "share_id": share_id, "is_active": False}


def delete_share_link(
    db: Session,
    owner_device_id: int,
    share_id: int
) -> dict:
    """Delete a share link."""
    share_link = share_crud.get_by_id(db, share_id)
    if not share_link:
        raise HTTPException(status_code=404, detail="Share link not found")

    if share_link.owner_device_id != owner_device_id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this share link")

    share_crud.delete(db, share_id)

    return {"status": "ok", "share_id": share_id}
