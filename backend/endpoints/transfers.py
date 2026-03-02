import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.deps import get_db
from backend.schema.transfer import (
    TransferRequestIn, TransferRequestOut,
    TransferActionIn, TransferCancelIn, TransferOut
)
from backend.service import transfer_service
from backend.crud import transfer as transfer_crud
from backend.crud import device as device_crud

router = APIRouter()


@router.post("/start", response_model=TransferRequestOut)
def start_transfer(payload: TransferRequestIn, db: Session = Depends(get_db)):
    row = transfer_service.create_transfer_request(
        db=db,
        sender_device_id=payload.sender_device_id,
        receiver_device_id=payload.receiver_device_id,
        files=[f.model_dump() for f in payload.files],
    )
    return {"transfer_id": row.transfer_id, "created_at": row.created_at}


@router.get("/{transfer_id}", response_model=TransferOut)
def get_transfer(transfer_id: str, db: Session = Depends(get_db)):
    row = transfer_crud.get_by_transfer_id(db, transfer_id)
    if not row:
        return None  # FastAPI will return 200 null; if you prefer 404, I’ll adjust
    return row


@router.post("/accept", response_model=TransferOut)
def accept(payload: TransferActionIn, db: Session = Depends(get_db)):
    return transfer_service.accept_transfer(db, payload.receiver_device_id, payload.transfer_id)


@router.post("/reject", response_model=TransferOut)
def reject(payload: TransferActionIn, db: Session = Depends(get_db)):
    return transfer_service.reject_transfer(db, payload.receiver_device_id, payload.transfer_id)


@router.post("/cancel", response_model=TransferOut)
def cancel(payload: TransferCancelIn, db: Session = Depends(get_db)):
    return transfer_service.cancel_transfer(db, payload.sender_device_id, payload.transfer_id)


@router.get("/incoming/{receiver_device_id}", response_model=List[TransferOut])
def incoming(receiver_device_id: str, db: Session = Depends(get_db)):
    receiver = device_crud.get_by_device_id(db, receiver_device_id)
    if not receiver:
        return []
    return transfer_crud.list_incoming(db, receiver.id)


@router.get("/outgoing/{sender_device_id}", response_model=List[TransferOut])
def outgoing(sender_device_id: str, db: Session = Depends(get_db)):
    sender = device_crud.get_by_device_id(db, sender_device_id)
    if not sender:
        return []
    return transfer_crud.list_outgoing(db, sender.id)