import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

import secrets
from pathlib import Path
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from backend.crud import device as device_crud
from backend.crud import transfer as transfer_crud
from backend.crud import upload as upload
from backend.crud import chunk as chunk_crud

from backend.models.chunk import UploadSession
from backend.models.chunk import Chunk
from backend.models.transfer import TransferFile

from backend.service import storage_service
from backend.utility.hashing import sha256_file


def _new_session_id() -> str:
    return secrets.token_urlsafe(24)[:48]


def init_upload_session(
    db: Session,
    uploader_device_id: str,
    transfer_id: str,
    transfer_file_db_id: int,
    filename: str,
    total_bytes: int,
    chunk_size: int,
    total_chunks: int,
) -> UploadSession:
    uploader = device_crud.get_by_device_id(db, uploader_device_id)
    if not uploader:
        raise HTTPException(status_code=404, detail="Uploader device not found")

    t = transfer_crud.get_by_transfer_id(db, transfer_id)
    if not t:
        raise HTTPException(status_code=404, detail="Transfer not found")

    if not t.is_accepted or t.is_rejected or t.is_cancelled:
        raise HTTPException(status_code=409, detail="Transfer is not in accepted state")

    # Only sender can upload chunks (v1 policy)
    if t.sender_device_id != uploader.id:
        raise HTTPException(status_code=403, detail="Only sender can upload chunks")

    tf = db.query(TransferFile).filter(TransferFile.id == transfer_file_db_id, TransferFile.transfer_id == t.id).first()
    if not tf:
        raise HTTPException(status_code=404, detail="Transfer file not found for this transfer")

    session_id = _new_session_id()

    row = UploadSession(
        session_id=session_id,
        transfer_id=t.id,
        transfer_file_id=tf.id,
        uploader_device_id=uploader.id,
        filename=filename,
        total_bytes=total_bytes,
        chunk_size=chunk_size,
        total_chunks=total_chunks,
        bytes_received=0,
        is_finalized=False,
    )
    return upload.create(db, row)


async def upload_chunk(
    db: Session,
    session_id: str,
    chunk_index: int,
    upload_file: UploadFile,
) -> Chunk:
    s = upload.get_by_session_id(db, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Upload session not found")

    if s.is_finalized:
        raise HTTPException(status_code=409, detail="Upload session already finalized")

    if chunk_index < 0 or chunk_index >= int(s.total_chunks):
        raise HTTPException(status_code=400, detail="Chunk index out of range")

    existing = chunk_crud.get_by_session_and_index(db, s.id, chunk_index)
    if existing:
        # idempotent upload: if already received, just return it
        return existing

    # Save chunk to disk
    dest = storage_service.chunk_path(transfer_id=str(s.transfer.transfer_id), session_id=s.session_id, chunk_index=chunk_index)
    size = await storage_service.save_chunk(upload_file, dest)

    # Persist chunk row
    row = Chunk(
        upload_session_id=s.id,
        chunk_index=chunk_index,
        size_bytes=size,
        stored_path=str(dest),
        is_received=True,
    )
    db.add(row)

    # Update bytes_received safely
    s.bytes_received = int(s.bytes_received) + int(size)

    db.commit()
    db.refresh(row)
    return row


def missing_chunks(db: Session, session_id: str) -> list[int]:
    s = upload.get_by_session_id(db, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Upload session not found")

    received = set(chunk_crud.list_received_indices(db, s.id))
    missing = [i for i in range(int(s.total_chunks)) if i not in received]
    return missing


def finalize_upload(db: Session, session_id: str, expected_sha256: str = "") -> tuple[str, str]:
    s = upload.get_by_session_id(db, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="Upload session not found")

    if s.is_finalized:
        # return existing final file info if you store it later; for now recompute
        final_path = storage_service.final_file_path(str(s.transfer.transfer_id), s.session_id, s.filename)
        digest = sha256_file(str(final_path)) if final_path.exists() else ""
        return str(final_path), digest

    missing = missing_chunks(db, session_id)
    if missing:
        raise HTTPException(status_code=409, detail=f"Missing chunks: {missing[:20]}{'...' if len(missing) > 20 else ''}")

    # Assemble in correct order
    chunk_files: list[Path] = [
        Path(storage_service.chunk_path(str(s.transfer.transfer_id), s.session_id, i))
        for i in range(int(s.total_chunks))
    ]

    final_path = storage_service.final_file_path(str(s.transfer.transfer_id), s.session_id, s.filename)
    storage_service.assemble_chunks(final_path, chunk_files)

    digest = sha256_file(str(final_path))

    if expected_sha256:
        # constant time compare
        if not secrets.compare_digest(digest.lower(), expected_sha256.lower()):
            raise HTTPException(status_code=422, detail="SHA256 mismatch: file corrupted or wrong checksum")

    s.is_finalized = True
    db.commit()

    return str(final_path), digest