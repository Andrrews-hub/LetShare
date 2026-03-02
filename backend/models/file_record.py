import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, DateTime, Integer, ForeignKey, func, BigInteger, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db.base import Base


class FileRecord(Base):
    __tablename__ = "file_records"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Device that owns this file
    device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)

    # File metadata
    filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(120), default="application/octet-stream")
    size_bytes: Mapped[int] = mapped_column(BigInteger)

    # SHA256 hash for deduplication and integrity verification
    sha256: Mapped[str] = mapped_column(String(64), default="", index=True)

    # Path relative to the device's storage root
    relative_path: Mapped[str] = mapped_column(String(512), default="")

    # Whether this file is a directory
    is_directory: Mapped[bool] = mapped_column(Boolean, default=False)

    # Parent directory reference (for nested files)
    parent_id: Mapped[int] = mapped_column(ForeignKey("file_records.id"), nullable=True)

    # Thumbnail path (for images)
    thumbnail_path: Mapped[str] = mapped_column(String(512), default="")

    # Last accessed time
    last_accessed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    device = relationship("Device", back_populates="files")
    parent = relationship("FileRecord", remote_side=[id], backref="children")
