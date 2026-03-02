import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, DateTime, Integer, ForeignKey, func, Boolean, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db.base import Base


class ShareLink(Base):
    __tablename__ = "share_links"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Unique token for the share link (used in URL)
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    # Device that created the share
    owner_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)

    # File or folder being shared (reference to file_record)
    file_record_id: Mapped[int] = mapped_column(ForeignKey("file_records.id"), index=True)

    # Optional: specific transfer this share is linked to
    transfer_id: Mapped[int] = mapped_column(ForeignKey("transfers.id"), nullable=True)

    # Access settings
    allow_download: Mapped[bool] = mapped_column(Boolean, default=True)
    allow_upload: Mapped[bool] = mapped_column(Boolean, default=False)

    # Password protection (optional)
    password_hash: Mapped[str] = mapped_column(String(128), default="")

    # Expiration settings (null means never expires)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Max number of accesses (null means unlimited)
    max_accesses: Mapped[int] = mapped_column(Integer, nullable=True)

    # Current access count
    access_count: Mapped[int] = mapped_column(Integer, default=0)

    # Whether the link is active
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Optional description/title for the share
    title: Mapped[str] = mapped_column(String(255), default="")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    owner = relationship("Device", foreign_keys=[owner_device_id])
    file_record = relationship("FileRecord")
    transfer = relationship("Transfer")
