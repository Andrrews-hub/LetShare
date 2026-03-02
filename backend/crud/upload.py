import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import Optional
from sqlalchemy.orm import Session
from backend.models.chunk import UploadSession


def get_by_session_id(db: Session, session_id: str) -> Optional[UploadSession]:
    return db.query(UploadSession).filter(UploadSession.session_id == session_id).first()


def create(db: Session, obj: UploadSession) -> UploadSession:
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj