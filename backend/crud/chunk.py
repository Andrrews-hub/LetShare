import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import Optional
from sqlalchemy.orm import Session
from backend.models.chunk import Chunk


def get_by_session_and_index(db: Session, upload_session_id: int, chunk_index: int) -> Optional[Chunk]:
    return (
        db.query(Chunk)
        .filter(Chunk.upload_session_id == upload_session_id, Chunk.chunk_index == chunk_index)
        .first()
    )


def list_received_indices(db: Session, upload_session_id: int) -> list[int]:
    rows = db.query(Chunk.chunk_index).filter(Chunk.upload_session_id == upload_session_id).all()
    return [int(r[0]) for r in rows]