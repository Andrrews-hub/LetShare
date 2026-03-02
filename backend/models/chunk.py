import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from datetime import datetime
from sqlalchemy import String, BigInteger, DateTime, Boolean, ForeignKey, func, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.db.base import Base


class Chunk(Base):
    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    upload_session_id: Mapped[int] = mapped_column(ForeignKey("upload_sessions.id"), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    stored_path: Mapped[str] = mapped_column(String(512))
    is_received: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class UploadSession(Base):
    __tablename__ = "upload_sessions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    session_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    transfer_id: Mapped[int] = mapped_column(ForeignKey("transfers.id"), index=True)
    transfer_file_id: Mapped[int] = mapped_column(ForeignKey("transfer_files.id"), index=True)

    uploader_device_id: Mapped[int] = mapped_column(ForeignKey("devices.id"), index=True)

    filename: Mapped[str] = mapped_column(String(255))
    total_bytes: Mapped[int] = mapped_column(BigInteger)
    chunk_size: Mapped[int] = mapped_column(BigInteger)
    total_chunks: Mapped[int] = mapped_column(BigInteger)

    bytes_received: Mapped[int] = mapped_column(BigInteger, default=0)

    project_root: Mapped[str] = mapped_column(String(512), default="")  # Project root directory path

    is_finalized: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    transfer = relationship("Transfer")
    transfer_file = relationship("TransferFile")