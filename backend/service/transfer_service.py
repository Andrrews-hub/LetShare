import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

import secrets
from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.crud import device as device_crud
from backend.crud import transfer as transfer_crud
from backend.crud import transfer_file as transfer_file_crud
from backend.models.transfer import Transfer


def _new_transfer_id() -> str:
    return secrets.token_urlsafe(24)[:48]


def _ensure_device_ok_for_transfer(sender, receiver):
    if sender.is_blocked or receiver.is_blocked:
        raise HTTPException(status_code=403, detail="Transfer not allowed (device blocked)")
    if not sender.is_trusted or not receiver.is_trusted:
        raise HTTPException(status_code=403, detail="Transfer requires trusted pairing")
    if sender.id == receiver.id:
        raise HTTPException(status_code=400, detail="Cannot transfer to same device")


def create_transfer_request(db: Session, sender_device_id: str, receiver_device_id: str, files: list[dict]) -> Transfer:
    sender = device_crud.get_by_device_id(db, sender_device_id)
    receiver = device_crud.get_by_device_id(db, receiver_device_id)

    if not sender or not receiver:
        raise HTTPException(status_code=404, detail="Sender or receiver device not found")

    _ensure_device_ok_for_transfer(sender, receiver)

    if not files:
        raise HTTPException(status_code=400, detail="Files list cannot be empty")

    transfer_id = _new_transfer_id()
    row = Transfer(
        transfer_id=transfer_id,
        sender_device_id=sender.id,
        receiver_device_id=receiver.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    transfer_file_crud.bulk_create(db, row.id, files)
    db.commit()
    db.refresh(row)

    return row


def accept_transfer(db: Session, receiver_device_id: str, transfer_id: str) -> Transfer:
    receiver = device_crud.get_by_device_id(db, receiver_device_id)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver device not found")

    row = transfer_crud.get_by_transfer_id(db, transfer_id)
    if not row:
        raise HTTPException(status_code=404, detail="Transfer not found")

    if row.receiver_device_id != receiver.id:
        raise HTTPException(status_code=403, detail="This transfer is not for this receiver")

    if row.is_cancelled:
        raise HTTPException(status_code=409, detail="Transfer already cancelled")
    if row.is_rejected:
        raise HTTPException(status_code=409, detail="Transfer already rejected")

    row.is_accepted = True
    row.is_rejected = False
    db.commit()
    db.refresh(row)
    return row


def reject_transfer(db: Session, receiver_device_id: str, transfer_id: str) -> Transfer:
    receiver = device_crud.get_by_device_id(db, receiver_device_id)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver device not found")

    row = transfer_crud.get_by_transfer_id(db, transfer_id)
    if not row:
        raise HTTPException(status_code=404, detail="Transfer not found")

    if row.receiver_device_id != receiver.id:
        raise HTTPException(status_code=403, detail="This transfer is not for this receiver")

    if row.is_cancelled:
        raise HTTPException(status_code=409, detail="Transfer already cancelled")
    if row.is_accepted:
        raise HTTPException(status_code=409, detail="Transfer already accepted")

    row.is_rejected = True
    row.is_accepted = False
    db.commit()
    db.refresh(row)
    return row


def cancel_transfer(db: Session, sender_device_id: str, transfer_id: str) -> Transfer:
    sender = device_crud.get_by_device_id(db, sender_device_id)
    if not sender:
        raise HTTPException(status_code=404, detail="Sender device not found")

    row = transfer_crud.get_by_transfer_id(db, transfer_id)
    if not row:
        raise HTTPException(status_code=404, detail="Transfer not found")

    if row.sender_device_id != sender.id:
        raise HTTPException(status_code=403, detail="Only the sender can cancel this transfer")

    if row.is_accepted:
        raise HTTPException(status_code=409, detail="Cannot cancel after accept (use chunk cancel later)")

    row.is_cancelled = True
    db.commit()
    db.refresh(row)
    return row