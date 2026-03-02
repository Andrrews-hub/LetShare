import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import Optional
from sqlalchemy.orm import Session
from backend.models.transfer import Transfer


def get_by_transfer_id(db: Session, transfer_id: str) -> Optional[Transfer]:
    return db.query(Transfer).filter(Transfer.transfer_id == transfer_id).first()


def list_incoming(db: Session, receiver_id: int) -> list[Transfer]:
    return (
        db.query(Transfer)
        .filter(Transfer.receiver_device_id == receiver_id)
        .order_by(Transfer.id.desc())
        .all()
    )


def list_outgoing(db: Session, sender_id: int) -> list[Transfer]:
    return (
        db.query(Transfer)
        .filter(Transfer.sender_device_id == sender_id)
        .order_by(Transfer.id.desc())
        .all()
    )