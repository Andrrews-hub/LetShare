from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class AuditLogCreate(BaseModel):
    action_type: str = Field(..., max_length=50)
    actor_device_id: Optional[int] = None
    target_device_id: Optional[int] = None
    reference_id: Optional[int] = None
    details: str = Field("", max_length=2000)
    status: str = Field("success", max_length=20)
    ip_address: str = Field("", max_length=45)


class AuditLogOut(BaseModel):
    id: int
    action_type: str
    actor_device_id: Optional[int]
    target_device_id: Optional[int]
    reference_id: Optional[int]
    details: str
    status: str
    ip_address: str
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogListOut(BaseModel):
    logs: list[AuditLogOut]
    total: int
    limit: int
    offset: int


class AuditLogFilter(BaseModel):
    device_id: Optional[int] = None
    action_type: Optional[str] = None
    limit: int = Field(100, ge=1, le=500)
    offset: int = Field(0, ge=0)
