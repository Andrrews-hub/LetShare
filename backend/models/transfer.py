import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, DateTime, Boolean, ForeignKey, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db.base import Base


class TransferFile(Base):
    __tablename__ = "transfer_files"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    transfer_id: Mapped[int] = mapped_column(ForeignKey("transfers.id"), index=True)

    filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(120), default="application/octet-stream")
    size_bytes: Mapped[int] = mapped_column(Integer)
    sha256: Mapped[str] = mapped_column(String(64), default="")

    transfer = relationship("Transfer", back_populates="files")


class Transfer(Base):
    __tablename__ = "transfers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    transfer_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    sender_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)
    receiver_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)

    # lifecycle flags
    is_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_rejected: Mapped[bool] = mapped_column(Boolean, default=False)
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    sender = relationship("Device", foreign_keys=[sender_device_id])
    receiver = relationship("Device", foreign_keys=[receiver_device_id])

    files = relationship("TransferFile", back_populates="transfer", cascade="all, delete-orphan")