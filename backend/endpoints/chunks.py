import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from backend.crud import upload as us_crud

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from backend.core.deps import get_db
from backend.schema.chunk import (
    ChunkInitIn, ChunkInitOut,
    ChunkUploadOut, MissingChunksOut, FinalizeOut
)
from backend.service import chunk_service

router = APIRouter()


@router.post("/init", response_model=ChunkInitOut)
def init(payload: ChunkInitIn, db: Session = Depends(get_db)):
    s = chunk_service.init_upload_session(
        db=db,
        uploader_device_id=payload.uploader_device_id,
        transfer_id=payload.transfer_id,
        transfer_file_db_id=payload.transfer_file_db_id,
        filename=payload.filename,
        total_bytes=payload.total_bytes,
        chunk_size=payload.chunk_size,
        total_chunks=payload.total_chunks,
    )
    return {"session_id": s.session_id, "total_chunks": int(s.total_chunks)}


@router.post("/{session_id}/{chunk_index}", response_model=ChunkUploadOut)
async def upload(
    session_id: str,
    chunk_index: int,
    chunk: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    row = await chunk_service.upload_chunk(db=db, session_id=session_id, chunk_index=chunk_index, upload_file=chunk)
    return {"session_id": session_id, "chunk_index": int(row.chunk_index), "received": True}


@router.get("/{session_id}/missing", response_model=MissingChunksOut)
def missing(session_id: str, db: Session = Depends(get_db)):
    m = chunk_service.missing_chunks(db=db, session_id=session_id)
    return {"session_id": session_id, "missing": m}


@router.post("/{session_id}/finalize", response_model=FinalizeOut)
def finalize(session_id: str, expected_sha256: str = "", db: Session = Depends(get_db)):
    final_path, digest = chunk_service.finalize_upload(db=db, session_id=session_id, expected_sha256=expected_sha256)
    return {"session_id": session_id, "finalized": True, "file_path": final_path, "sha256": digest}