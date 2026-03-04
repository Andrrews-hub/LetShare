import os
import sys
from pathlib import Path

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from backend.core.deps import get_db
from backend.crud import file_record as file_crud
from backend.crud import device as device_crud
from backend.schema.file import (
    FileCreate, FileUpdate, FileOut, FileListOut,
    FileSearchQuery, FileBrowseQuery
)
from backend.models.file_record import FileRecord

router = APIRouter()


@router.get("/", response_model=FileListOut)
def list_files(
    device_id: Optional[str] = Query(None, description="Device ID (string identifier)"),
    device_id_int: Optional[int] = Query(None, alias="deviceId", description="Device ID (integer)"),
    parent_id: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """List files for a device or all files."""
    # Resolve device_id from either parameter
    resolved_device_id = device_id_int or device_id
    
    # If device_id is provided as string, convert to int using device lookup
    if resolved_device_id and isinstance(resolved_device_id, str):
        device = device_crud.get_by_device_id(db, resolved_device_id)
        if device:
            resolved_device_id = device.id
        else:
            resolved_device_id = None
    
    if resolved_device_id:
        files = file_crud.get_by_device(
            db=db,
            device_id=int(resolved_device_id),
            parent_id=parent_id,
            limit=limit,
            offset=offset
        )
        total = file_crud.count_by_device(db, int(resolved_device_id))
    else:
        # Return all files if no device specified
        files = file_crud.get_all(db, limit=limit, offset=offset)
        total = file_crud.count_all(db)

    return {
        "files": files,
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.post("/", response_model=FileOut)
def create_file(payload: FileCreate, db: Session = Depends(get_db)):
    """Create a new file record."""
    # Verify device exists by primary key
    device = device_crud.get_by_id(db, payload.device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    # Check if parent directory exists if specified
    if payload.parent_id:
        parent = file_crud.get_by_id(db, payload.parent_id)
        if not parent or not parent.is_directory:
            raise HTTPException(status_code=400, detail="Parent directory not found")

    return file_crud.create(
        db=db,
        device_id=payload.device_id,
        filename=payload.filename,
        mime_type=payload.mime_type,
        size_bytes=payload.size_bytes,
        sha256=payload.sha256,
        relative_path=payload.relative_path,
        is_directory=payload.is_directory,
        parent_id=payload.parent_id,
        thumbnail_path=payload.thumbnail_path
    )


@router.get("/browse", response_model=FileListOut)
def browse_files_get(
    device_id: Optional[str] = Query(None, description="Device ID (string identifier)"),
    device_id_int: Optional[int] = Query(None, alias="deviceId", description="Device ID (integer)"),
    parent_id: Optional[int] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Browse files for a device (GET version)."""
    # Resolve device_id from either parameter
    resolved_device_id = device_id_int or device_id
    
    # If device_id is provided as string, convert to int using device lookup
    if resolved_device_id and isinstance(resolved_device_id, str):
        device = device_crud.get_by_device_id(db, resolved_device_id)
        if device:
            resolved_device_id = device.id
        else:
            resolved_device_id = None
    
    if resolved_device_id:
        files = file_crud.get_by_device(
            db=db,
            device_id=int(resolved_device_id),
            parent_id=parent_id,
            limit=limit,
            offset=offset
        )
        total = file_crud.count_by_device(db, int(resolved_device_id))
    else:
        # Return all files if no device specified
        files = file_crud.get_all(db, limit=limit, offset=offset)
        total = file_crud.count_all(db)

    return {
        "files": files,
        "total": total,
        "limit": limit,
        "offset": offset
    }


@router.post("/browse", response_model=FileListOut)
def browse_files(payload: FileBrowseQuery, db: Session = Depends(get_db)):
    """Browse files for a device."""
    # Verify device exists by primary key
    device = device_crud.get_by_id(db, payload.device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    files = file_crud.get_by_device(
        db=db,
        device_id=payload.device_id,
        parent_id=payload.parent_id,
        limit=payload.limit,
        offset=payload.offset
    )
    total = file_crud.count_by_device(db, payload.device_id)

    return {
        "files": files,
        "total": total,
        "limit": payload.limit,
        "offset": payload.offset
    }


@router.get("/search", response_model=list[FileOut])
def search_files_get(
    device_id: Optional[str] = Query(None, description="Device ID (string identifier)"),
    device_id_int: Optional[int] = Query(None, alias="deviceId", description="Device ID (integer)"),
    query: str = Query(...),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Search files by filename (GET version)."""
    # Resolve device_id from either parameter
    resolved_device_id = device_id_int or device_id
    
    # If device_id is provided as string, convert to int using device lookup
    if resolved_device_id and isinstance(resolved_device_id, str):
        device = device_crud.get_by_device_id(db, resolved_device_id)
        if device:
            resolved_device_id = device.id
        else:
            resolved_device_id = None
    
    if resolved_device_id:
        return file_crud.search(
            db=db,
            device_id=int(resolved_device_id),
            query=query,
            limit=limit
        )
    else:
        # Search all files if no device specified
        return (
            db.query(FileRecord)
            .filter(FileRecord.filename.ilike(f"%{query}%"))
            .order_by(FileRecord.filename)
            .limit(limit)
            .all()
        )


@router.post("/search", response_model=list[FileOut])
def search_files(payload: FileSearchQuery, db: Session = Depends(get_db)):
    """Search files by filename."""
    # Verify device exists by primary key
    device = device_crud.get_by_id(db, payload.device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return file_crud.search(
        db=db,
        device_id=payload.device_id,
        query=payload.query,
        limit=payload.limit
    )


@router.get("/download/{file_id}")
def download_file(file_id: int, db: Session = Depends(get_db)):
    """Download a file by ID."""
    from backend.crud import upload as upload_crud
    from backend.crud import transfer as transfer_crud
    
    file_record = file_crud.get_by_id(db, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    
    if file_record.is_directory:
        raise HTTPException(status_code=400, detail="Cannot download a directory")
    
    # Get the device to find the storage path
    device = device_crud.get_by_id(db, file_record.device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # First, try the device storage path: storage/devices/{device_id}/{relative_path}
    storage_base = Path("storage") / "devices" / str(device.id)
    # Strip leading slash from relative_path to avoid creating absolute paths on Windows
    relative_path = file_record.relative_path.lstrip('/') if file_record.relative_path else None
    file_path = storage_base / relative_path if relative_path else storage_base / file_record.filename
    
    file_found = file_path.exists()
    
    # If not found in device storage, try transfer storage
    if not file_found:
        # Look for the file in transfer storage by searching upload sessions
        sessions = upload_crud.get_finalized_sessions_by_filename(db, file_record.filename)
        
        for session in sessions:
            # Get the transfer to build the path
            transfer = transfer_crud.get_by_id(db, session.transfer_id)
            if not transfer:
                continue
            
            # Check transfer storage path: storage/transfers/{transfer_id}/{session_id}/final/{filename}
            transfer_storage_path = Path("storage") / "transfers" / transfer.transfer_id / session.session_id / "final" / session.filename
            
            if transfer_storage_path.exists():
                file_path = transfer_storage_path
                file_found = True
                break
    
    if not file_found:
        raise HTTPException(status_code=404, detail="File not found on disk")
    
    # Update last accessed time
    file_crud.update_last_accessed(db, file_id)
    
    return FileResponse(
        path=str(file_path),
        filename=file_record.filename,
        media_type=file_record.mime_type
    )


@router.get("/{file_id}", response_model=FileOut)
def get_file(file_id: int, db: Session = Depends(get_db)):
    """Get a file by ID."""
    file_record = file_crud.get_by_id(db, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    return file_record


@router.put("/{file_id}", response_model=FileOut)
def update_file(file_id: int, payload: FileUpdate, db: Session = Depends(get_db)):
    """Update a file record."""
    file_record = file_crud.get_by_id(db, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")

    if payload.filename is not None:
        file_record.filename = payload.filename
    if payload.relative_path is not None:
        file_record.relative_path = payload.relative_path
    if payload.thumbnail_path is not None:
        file_record.thumbnail_path = payload.thumbnail_path

    db.commit()
    db.refresh(file_record)
    return file_record


@router.delete("/{file_id}")
def delete_file(file_id: int, db: Session = Depends(get_db)):
    """Delete a file record."""
    if not file_crud.delete(db, file_id):
        raise HTTPException(status_code=404, detail="File not found")
    return {"status": "ok", "file_id": file_id}


@router.post("/{file_id}/access")
def access_file(file_id: int, db: Session = Depends(get_db)):
    """Record file access and update last accessed timestamp."""
    file_record = file_crud.update_last_accessed(db, file_id)
    if not file_record:
        raise HTTPException(status_code=404, detail="File not found")
    return {"status": "ok", "file_id": file_id}
