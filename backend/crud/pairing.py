import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from typing import Union
from sqlalchemy.orm import Session
from backend.models.pairing import PairingSession


def create(
    db: Session,
    session_id: str,
    pin_code: str,
    requester_id: int,
    receiver_id: int,
    expires_at: datetime
) -> PairingSession:
    row = PairingSession(
        session_id=session_id,
        pin_code=pin_code,
        requester_device_id=requester_id,
        receiver_device_id=receiver_id,
        expires_at=expires_at,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def get_by_session_id(db: Session, session_id: str) -> Union[PairingSession, None]:
    return db.query(PairingSession).filter(PairingSession.session_id == session_id).first()

def mark_accepted(db: Session, row: PairingSession) -> PairingSession:
    row.is_accepted = True
    row.is_rejected = False
    db.commit()
    db.refresh(row)
    return row

def mark_rejected(db: Session, row: PairingSession) -> PairingSession:
    row.is_rejected = True
    row.is_accepted = False
    db.commit()
    db.refresh(row)
    return row