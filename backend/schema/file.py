from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class FileCreate(BaseModel):
    device_id: int
    filename: str = Field(..., max_length=255)
    mime_type: str = Field("application/octet-stream", max_length=120)
    size_bytes: int = Field(..., ge=0)
    sha256: str = Field("", max_length=64)
    relative_path: str = Field("", max_length=512)
    is_directory: bool = False
    parent_id: Optional[int] = None
    thumbnail_path: str = Field("", max_length=512)


class FileUpdate(BaseModel):
    filename: Optional[str] = Field(None, max_length=255)
    relative_path: Optional[str] = Field(None, max_length=512)
    thumbnail_path: Optional[str] = Field(None, max_length=512)


class FileOut(BaseModel):
    id: int
    device_id: int
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str
    relative_path: str
    is_directory: bool
    parent_id: Optional[int]
    thumbnail_path: str
    last_accessed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FileListOut(BaseModel):
    files: list[FileOut]
    total: int
    limit: int
    offset: int


class FileSearchQuery(BaseModel):
    device_id: int
    query: str = Field(..., max_length=255)
    limit: int = Field(50, ge=1, le=100)


class FileBrowseQuery(BaseModel):
    device_id: int
    parent_id: Optional[int] = None
    limit: int = Field(100, ge=1, le=500)
    offset: int = Field(0, ge=0)
