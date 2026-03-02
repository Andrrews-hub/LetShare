import sys
import os

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.core.deps import get_db
from backend.schema.device import DeviceCreate, DeviceOut
from backend.crud import device as device_crud

router = APIRouter()

@router.post("/register", response_model=DeviceOut)
def register_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    existing = device_crud.get_by_device_id(db, payload.device_id)
    if existing:
        return existing
    return device_crud.create(db, payload)

@router.get("/devices", response_model=list[DeviceOut])
def list_devices(db: Session = Depends(get_db)):
    return device_crud.list_all(db)