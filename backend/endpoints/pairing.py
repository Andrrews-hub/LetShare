import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.deps import get_db
from backend.schema.pairing import (
    PairingRequestIn, PairingRequestOut,
    PairingAcceptIn, PairingRejectIn, PairingStatusOut,
    DeviceTrustActionIn,
)
from backend.service import pairing_service

router = APIRouter()


@router.post("/request", response_model=PairingRequestOut)
def request_pairing(payload: PairingRequestIn, db: Session = Depends(get_db)):
    row = pairing_service.create_pairing_request(
        db=db,
        requester_device_id=payload.requester_device_id,
        receiver_device_id=payload.receiver_device_id,
        ttl_seconds=payload.ttl_seconds,
    )
    return {
        "session_id": row.session_id,
        "pin_code": row.pin_code,
        "expires_at": row.expires_at,
    }


@router.post("/accept", response_model=PairingStatusOut)
def accept_pairing(payload: PairingAcceptIn, db: Session = Depends(get_db)):
    row = pairing_service.accept_pairing(
        db=db,
        receiver_device_id=payload.receiver_device_id,
        session_id=payload.session_id,
        pin_code=payload.pin_code,
    )
    return {
        "session_id": row.session_id,
        "is_accepted": row.is_accepted,
        "is_rejected": row.is_rejected,
        "expires_at": row.expires_at,
    }


@router.post("/reject", response_model=PairingStatusOut)
def reject_pairing(payload: PairingRejectIn, db: Session = Depends(get_db)):
    row = pairing_service.reject_pairing(
        db=db,
        receiver_device_id=payload.receiver_device_id,
        session_id=payload.session_id,
    )
    return {
        "session_id": row.session_id,
        "is_accepted": row.is_accepted,
        "is_rejected": row.is_rejected,
        "expires_at": row.expires_at,
    }


@router.post("/block")
def block(payload: DeviceTrustActionIn, db: Session = Depends(get_db)):
    # actor_device_id reserved for later auth/permissions; for now it’s accepted but not enforced
    target = pairing_service.block_device(db=db, target_device_id=payload.target_device_id)
    return {"status": "ok", "blocked": True, "target_device_id": target.device_id}


@router.post("/unblock")
def unblock(payload: DeviceTrustActionIn, db: Session = Depends(get_db)):
    target = pairing_service.unblock_device(db=db, target_device_id=payload.target_device_id)
    return {"status": "ok", "blocked": False, "target_device_id": target.device_id}