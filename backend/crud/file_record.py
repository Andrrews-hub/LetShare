import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from backend.models.file_record import FileRecord


def create(
    db: Session,
    device_id: int,
    filename: str,
    mime_type: str,
    size_bytes: int,
    sha256: str = "",
    relative_path: str = "",
    is_directory: bool = False,
    parent_id: Optional[int] = None,
    thumbnail_path: str = ""
) -> FileRecord:
    """Create a new file record."""
    file_record = FileRecord(
        device_id=device_id,
        filename=filename,
        mime_type=mime_type,
        size_bytes=size_bytes,
        sha256=sha256,
        relative_path=relative_path,
        is_directory=is_directory,
        parent_id=parent_id,
        thumbnail_path=thumbnail_path
    )
    db.add(file_record)
    db.commit()
    db.refresh(file_record)
    return file_record


def get_by_id(db: Session, file_id: int) -> Optional[FileRecord]:
    """Get a file record by ID."""
    return db.query(FileRecord).filter(FileRecord.id == file_id).first()


def get_by_sha256(db: Session, sha256: str) -> Optional[FileRecord]:
    """Get a file record by SHA256 hash (for deduplication)."""
    return db.query(FileRecord).filter(FileRecord.sha256 == sha256).first()


def get_by_device(
    db: Session,
    device_id: int,
    parent_id: Optional[int] = None,
    limit: int = 100,
    offset: int = 0
) -> List[FileRecord]:
    """Get files for a specific device, optionally filtered by parent folder."""
    query = db.query(FileRecord).filter(FileRecord.device_id == device_id)
    if parent_id is None:
        query = query.filter(FileRecord.parent_id == None)
    else:
        query = query.filter(FileRecord.parent_id == parent_id)
    return (
        query
        .order_by(FileRecord.is_directory.desc(), FileRecord.filename)
        .offset(offset)
        .limit(limit)
        .all()
    )


def update_last_accessed(db: Session, file_id: int) -> Optional[FileRecord]:
    """Update the last accessed timestamp for a file."""
    file_record = get_by_id(db, file_id)
    if file_record:
        file_record.last_accessed_at = datetime.utcnow()
        db.commit()
        db.refresh(file_record)
    return file_record


def delete(db: Session, file_id: int) -> bool:
    """Delete a file record and all its related share links."""
    from backend.crud import share_link as share_link_crud
    
    file_record = get_by_id(db, file_id)
    if file_record:
        # First, delete all share links that reference this file record
        share_links = db.query(share_link_crud.ShareLink).filter(
            share_link_crud.ShareLink.file_record_id == file_id
        ).all()
        
        for share_link in share_links:
            db.delete(share_link)
        
        # Now delete the file record
        db.delete(file_record)
        db.commit()
        return True
    return False


def search(
    db: Session,
    device_id: int,
    query: str,
    limit: int = 50
) -> List[FileRecord]:
    """Search files by filename for a specific device."""
    return (
        db.query(FileRecord)
        .filter(
            FileRecord.device_id == device_id,
            FileRecord.filename.ilike(f"%{query}%")
        )
        .order_by(FileRecord.filename)
        .limit(limit)
        .all()
    )


def count_by_device(db: Session, device_id: int) -> int:
    """Count files for a specific device."""
    return db.query(FileRecord).filter(FileRecord.device_id == device_id).count()


def get_all(db: Session, limit: int = 100, offset: int = 0) -> List[FileRecord]:
    """Get all files, optionally filtered by parent folder."""
    return (
        db.query(FileRecord)
        .order_by(FileRecord.is_directory.desc(), FileRecord.filename)
        .offset(offset)
        .limit(limit)
        .all()
    )


def count_all(db: Session) -> int:
    """Count all files."""
    return db.query(FileRecord).count()
