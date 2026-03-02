import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from backend.core.deps import get_db
from backend.crud import device as device_crud
from backend.schema.device import DeviceCreate, DeviceOut

router = APIRouter()


class DeviceRegisterIn(BaseModel):
    device_id: str = Field(..., max_length=64)
    name: str = Field(..., max_length=100)
    ip_address: str = Field(..., max_length=45)


class DeviceLoginIn(BaseModel):
    device_id: str = Field(..., max_length=64)


class DeviceLoginOut(BaseModel):
    device_id: str
    name: str
    is_trusted: bool
    is_blocked: bool


@router.post("/register", response_model=DeviceOut)
def register_device(payload: DeviceRegisterIn, db: Session = Depends(get_db)):
    """Register a new device."""
    # Check if device already exists
    existing = device_crud.get_by_device_id(db, payload.device_id)
    if existing:
        # Update existing device with new info
        existing.name = payload.name
        existing.ip_address = payload.ip_address
        db.commit()
        db.refresh(existing)
        return existing

    # Create new device
    device = device_crud.create(db, DeviceCreate(
        device_id=payload.device_id,
        name=payload.name,
        ip_address=payload.ip_address
    ))
    return device


@router.post("/login", response_model=DeviceLoginOut)
def login_device(payload: DeviceLoginIn, db: Session = Depends(get_db)):
    """Login/identify a device."""
    device = device_crud.get_by_device_id(db, payload.device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not registered")

    if device.is_blocked:
        raise HTTPException(status_code=403, detail="Device is blocked")

    return DeviceLoginOut(
        device_id=device.device_id,
        name=device.name,
        is_trusted=device.is_trusted,
        is_blocked=device.is_blocked
    )


@router.get("/device/{device_id}", response_model=DeviceOut)
def get_device(device_id: str, db: Session = Depends(get_db)):
    """Get device information."""
    device = device_crud.get_by_device_id(db, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device
