from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ShareLinkCreate(BaseModel):
    owner_device_id: int
    file_record_id: int
    transfer_id: Optional[int] = None
    allow_download: bool = True
    allow_upload: bool = False
    password: Optional[str] = Field(None, max_length=128)
    expires_at: Optional[datetime] = None
    max_accesses: Optional[int] = Field(None, ge=1)
    title: str = Field("", max_length=255)


class ShareLinkUpdate(BaseModel):
    allow_download: Optional[bool] = None
    allow_upload: Optional[bool] = None
    expires_at: Optional[datetime] = None
    max_accesses: Optional[int] = Field(None, ge=1)
    title: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = None


class ShareLinkOut(BaseModel):
    id: int
    token: str
    owner_device_id: int
    file_record_id: int
    transfer_id: Optional[int]
    allow_download: bool
    allow_upload: bool
    password_hash: str
    expires_at: Optional[datetime]
    max_accesses: Optional[int]
    access_count: int
    is_active: bool
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ShareLinkPublicOut(BaseModel):
    """Public-facing share link response (without sensitive data)."""
    id: int
    token: str
    file_record_id: int
    allow_download: bool
    allow_upload: bool
    expires_at: Optional[datetime]
    title: str
    created_at: datetime

    class Config:
        from_attributes = True


class ShareLinkListOut(BaseModel):
    links: list[ShareLinkOut]
    total: int
    limit: int
    offset: int


class ShareAccessIn(BaseModel):
    token: str
    password: Optional[str] = None


class ShareLinkDeactivateIn(BaseModel):
    owner_device_id: int
    share_id: int
