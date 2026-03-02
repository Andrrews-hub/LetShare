import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, DateTime, Boolean, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base


class PairingSession(Base):
    __tablename__ = "pairing_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # A unique session reference the frontend can use (QR can encode this)
    session_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    # Short PIN for manual pairing
    pin_code: Mapped[str] = mapped_column(String(12), index=True)

    requester_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)
    receiver_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)

    # lifecycle
    is_accepted: Mapped[bool] = mapped_column(Boolean, default=False)
    is_rejected: Mapped[bool] = mapped_column(Boolean, default=False)

    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    requester = relationship("Device", foreign_keys=[requester_device_id])
    receiver = relationship("Device", foreign_keys=[receiver_device_id])