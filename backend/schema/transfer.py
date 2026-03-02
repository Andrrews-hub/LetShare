import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from pydantic import BaseModel, Field
from typing import List


class TransferFileIn(BaseModel):
    filename: str = Field(..., max_length=255)
    mime_type: str = Field("application/octet-stream", max_length=120)
    size_bytes: int = Field(..., ge=1)
    sha256: str = Field("", max_length=64)

class TransferRequestIn(BaseModel):
    sender_device_id: str = Field(..., max_length=64)     # device.device_id
    receiver_device_id: str = Field(..., max_length=64)   # device.device_id
    files: List[TransferFileIn]


class TransferRequestOut(BaseModel):
    transfer_id: str
    created_at: datetime


class TransferActionIn(BaseModel):
    receiver_device_id: str = Field(..., max_length=64)
    transfer_id: str = Field(..., max_length=64)


class TransferCancelIn(BaseModel):
    sender_device_id: str = Field(..., max_length=64)
    transfer_id: str = Field(..., max_length=64)


class TransferFileOut(BaseModel):
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str

    class Config:
        from_attributes = True


class TransferOut(BaseModel):
    transfer_id: str
    sender_device_id: int
    receiver_device_id: int

    is_accepted: bool
    is_rejected: bool
    is_cancelled: bool

    created_at: datetime
    updated_at: datetime

    files: List[TransferFileOut]

    class Config:
        from_attributes = True