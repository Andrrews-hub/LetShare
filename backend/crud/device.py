# app/crud/device.py
import sys
from pathlib import Path
from typing import Optional

project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from backend.models.device import Device
from backend.schema.device import DeviceCreate

def get_by_device_id(db: Session, device_id: str) -> Optional[Device]:
    return db.query(Device).filter(Device.device_id == device_id).first()

def get_by_id(db: Session, id: int) -> Optional[Device]:
    """Get a device by primary key ID."""
    return db.query(Device).filter(Device.id == id).first()

def create(db: Session, payload: DeviceCreate) -> Device:
    device = Device(**payload.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device

def list_all(db: Session) -> list[Device]:
    return db.query(Device).order_by(Device.id.desc()).all()