import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from pydantic import BaseModel, Field
from typing import List


class ChunkInitIn(BaseModel):
    uploader_device_id: str = Field(..., max_length=64)   # device.device_id (client)
    transfer_id: str = Field(..., max_length=64)          # transfer.transfer_id

    # Which file in the transfer (we’ll use transfer_files.id for precision)
    transfer_file_db_id: int = Field(..., ge=1)

    filename: str = Field(..., max_length=255)
    total_bytes: int = Field(..., ge=1)
    chunk_size: int = Field(..., ge=1024)                 # at least 1KB
    total_chunks: int = Field(..., ge=1)

    expected_sha256: str = Field("", max_length=64)       # optional


class ChunkInitOut(BaseModel):
    session_id: str
    total_chunks: int


class ChunkUploadOut(BaseModel):
    session_id: str
    chunk_index: int
    received: bool


class MissingChunksOut(BaseModel):
    session_id: str
    missing: List[int]


class FinalizeOut(BaseModel):
    session_id: str
    finalized: bool
    file_path: str
    sha256: str