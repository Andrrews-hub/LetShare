import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, DateTime, Integer, ForeignKey, func, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Action types: 'transfer', 'pairing', 'share', 'device', 'auth'
    action_type: Mapped[str] = mapped_column(String(50), index=True)

    # Device that performed the action
    actor_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True, nullable=True)

    # Target device (if applicable)
    target_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True, nullable=True)

    # Transfer/Session reference (if applicable)
    reference_id: Mapped[int] = mapped_column(Integer, nullable=True)

    # Details in JSON format or plain text
    details: Mapped[str] = mapped_column(Text, default="")

    # Status: 'success', 'failed', 'pending'
    status: Mapped[str] = mapped_column(String(20), default="success")

    ip_address: Mapped[str] = mapped_column(String(45), default="")

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    actor = relationship("Device", foreign_keys=[actor_device_id])
    target = relationship("Device", foreign_keys=[target_device_id])
