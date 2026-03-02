from datetime import datetime
from pydantic import BaseModel, Field


class PairingRequestIn(BaseModel):
    requester_device_id: str = Field(..., max_length=64)   # device.device_id (client UUID)
    receiver_device_id: str = Field(..., max_length=64)    # device.device_id (client UUID)
    ttl_seconds: int = Field(300, ge=60, le=1800)          # default 5 min

class PairingRequestOut(BaseModel):
    session_id: str
    pin_code: str
    expires_at: datetime

class PairingAcceptIn(BaseModel):
    receiver_device_id: str = Field(..., max_length=64)
    session_id: str = Field(..., max_length=64)
    pin_code: str = Field(..., max_length=12)

class PairingRejectIn(BaseModel):
    receiver_device_id: str = Field(..., max_length=64)
    session_id: str = Field(..., max_length=64)

class PairingStatusOut(BaseModel):
    session_id: str
    is_accepted: bool
    is_rejected: bool
    expires_at: datetime

class DeviceTrustActionIn(BaseModel):
    actor_device_id: str = Field(..., max_length=64)   # who performs action (admin/local)
    target_device_id: str = Field(..., max_length=64)  # device to block/unblock/trust