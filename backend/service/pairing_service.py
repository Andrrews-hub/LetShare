from datetime import datetime, timedelta, timezone
import secrets
import string
import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.crud import device as device
from backend.crud import pairing as pairing


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _generate_session_id() -> str:
    # URL-safe random token (good for QR)
    return secrets.token_urlsafe(24)[:48]


def _generate_pin(length: int = 6) -> str:
    # Digits only to make it easy to type
    digits = string.digits
    return "".join(secrets.choice(digits) for _ in range(length))


def create_pairing_request(db: Session, requester_device_id: str, receiver_device_id: str, ttl_seconds: int):
    requester = device.get_by_device_id(db, requester_device_id)
    receiver = device.get_by_device_id(db, receiver_device_id)

    if not requester or not receiver:
        raise HTTPException(status_code=404, detail="Requester or receiver device not found")

    if requester.is_blocked or receiver.is_blocked:
        raise HTTPException(status_code=403, detail="Pairing not allowed (device blocked)")

    if requester.id == receiver.id:
        raise HTTPException(status_code=400, detail="Cannot pair device with itself")

    session_id = _generate_session_id()
    pin = _generate_pin(6)
    expires_at = _utcnow() + timedelta(seconds=ttl_seconds)

    row = pairing.create(
        db=db,
        session_id=session_id,
        pin_code=pin,
        requester_id=requester.id,
        receiver_id=receiver.id,
        expires_at=expires_at,
    )

    return row


def accept_pairing(db: Session, receiver_device_id: str, session_id: str, pin_code: str):
    receiver = device.get_by_device_id(db, receiver_device_id)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver device not found")

    row = pairing.get_by_session_id(db, session_id)
    if not row:
        raise HTTPException(status_code=404, detail="Pairing session not found")

    if row.receiver_device_id != receiver.id:
        raise HTTPException(status_code=403, detail="This pairing session is not for this device")

    now = _utcnow()
    if now > row.expires_at.replace(tzinfo=timezone.utc) if row.expires_at.tzinfo is None else row.expires_at:
        raise HTTPException(status_code=410, detail="Pairing session expired")

    if row.is_rejected:
        raise HTTPException(status_code=409, detail="Pairing session already rejected")

    # constant-time compare
    if not secrets.compare_digest(row.pin_code, pin_code):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid PIN")

    # Mark trusted relationship:
    # For v1 we simply mark BOTH as trusted (simple, works well on LAN).
    requester = device.get_by_device_id(db, row.requester_device_id)

    row = pairing.mark_accepted(db, row)

    # Trust both devices (simple policy for LAN apps)
    req_device = db.query(type(receiver)).filter(type(receiver).id == row.requester_device_id).first()
    if req_device:
        req_device.is_trusted = True
    receiver.is_trusted = True
    db.commit()

    return row


def reject_pairing(db: Session, receiver_device_id: str, session_id: str):
    receiver = device.get_by_device_id(db, receiver_device_id)
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver device not found")

    row = pairing.get_by_session_id(db, session_id)
    if not row:
        raise HTTPException(status_code=404, detail="Pairing session not found")

    if row.receiver_device_id != receiver.id:
        raise HTTPException(status_code=403, detail="This pairing session is not for this device")

    if row.is_accepted:
        raise HTTPException(status_code=409, detail="Pairing session already accepted")

    row = pairing.mark_rejected(db, row)
    return row


def block_device(db: Session, target_device_id: str):
    target = device.get_by_device_id(db, target_device_id)
    if not target:
        raise HTTPException(status_code=404, detail="Target device not found")
    target.is_blocked = True
    target.is_trusted = False
    db.commit()
    db.refresh(target)
    return target


def unblock_device(db: Session, target_device_id: str):
    target = device.get_by_device_id(db, target_device_id)
    if not target:
        raise HTTPException(status_code=404, detail="Target device not found")
    target.is_blocked = False
    db.commit()
    db.refresh(target)
    return target