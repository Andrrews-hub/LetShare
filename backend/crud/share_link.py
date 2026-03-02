import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.models.share_link import ShareLink


def create(
    db: Session,
    token: str,
    owner_device_id: int,
    file_record_id: int,
    transfer_id: Optional[int] = None,
    allow_download: bool = True,
    allow_upload: bool = False,
    password_hash: str = "",
    expires_at: Optional[datetime] = None,
    max_accesses: Optional[int] = None,
    title: str = ""
) -> ShareLink:
    """Create a new share link."""
    share_link = ShareLink(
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
    db.add(share_link)
    db.commit()
    db.refresh(share_link)
    return share_link


def get_by_id(db: Session, share_id: int) -> Optional[ShareLink]:
    """Get a share link by ID."""
    return db.query(ShareLink).filter(ShareLink.id == share_id).first()


def get_by_token(db: Session, token: str) -> Optional[ShareLink]:
    """Get a share link by token."""
    return db.query(ShareLink).filter(ShareLink.token == token).first()


def get_by_owner(
    db: Session,
    owner_device_id: int,
    limit: int = 100,
    offset: int = 0
) -> List[ShareLink]:
    """Get share links created by a specific device."""
    return (
        db.query(ShareLink)
        .filter(ShareLink.owner_device_id == owner_device_id)
        .order_by(ShareLink.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def increment_access(db: Session, share_id: int) -> Optional[ShareLink]:
    """Increment the access count for a share link."""
    share_link = get_by_id(db, share_id)
    if share_link:
        share_link.access_count += 1
        db.commit()
        db.refresh(share_link)
    return share_link


def deactivate(db: Session, share_id: int) -> Optional[ShareLink]:
    """Deactivate a share link."""
    share_link = get_by_id(db, share_id)
    if share_link:
        share_link.is_active = False
        db.commit()
        db.refresh(share_link)
    return share_link


def activate(db: Session, share_id: int) -> Optional[ShareLink]:
    """Activate a share link."""
    share_link = get_by_id(db, share_id)
    if share_link:
        share_link.is_active = True
        db.commit()
        db.refresh(share_link)
    return share_link


def delete(db: Session, share_id: int) -> bool:
    """Delete a share link."""
    share_link = get_by_id(db, share_id)
    if share_link:
        db.delete(share_link)
        db.commit()
        return True
    return False


def get_active_by_token(db: Session, token: str) -> Optional[ShareLink]:
    """Get an active share link by token, checking expiration."""
    share_link = get_by_token(db, token)
    if share_link and share_link.is_active:
        # Check expiration
        if share_link.expires_at and share_link.expires_at < datetime.utcnow():
            return None
        # Check max accesses
        if share_link.max_accesses and share_link.access_count >= share_link.max_accesses:
            return None
        return share_link
    return None


def list_active(db: Session, limit: int = 100, offset: int = 0) -> List[ShareLink]:
    """List all active share links."""
    return (
        db.query(ShareLink)
        .filter(ShareLink.is_active == True)
        .order_by(ShareLink.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def count_by_owner(db: Session, owner_device_id: int) -> int:
    """Count share links created by a specific device."""
    return db.query(ShareLink).filter(ShareLink.owner_device_id == owner_device_id).count()
