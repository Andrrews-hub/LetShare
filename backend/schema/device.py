# app/schemas/device.py
from pydantic import BaseModel, Field

class DeviceCreate(BaseModel):
    device_id: str = Field(..., max_length=64)
    name: str = Field(..., max_length=100)
    ip_address: str = Field(..., max_length=45)

class DeviceOut(BaseModel):
    id: int
    device_id: str
    name: str
    ip_address: str
    is_trusted: bool
    is_blocked: bool

    class Config:
        from_attributes = True