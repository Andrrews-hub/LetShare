import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from pathlib import Path
from fastapi import UploadFile
from backend.core.config import settings


def _base_storage_dir() -> Path:
    base = Path(settings.STORAGE_DIR) if hasattr(settings, "STORAGE_DIR") else Path("storage")
    base.mkdir(parents=True, exist_ok=True)
    return base


def chunk_path(transfer_id: str, session_id: str, chunk_index: int) -> Path:
    p = _base_storage_dir() / "transfers" / transfer_id / session_id / "chunks"
    p.mkdir(parents=True, exist_ok=True)
    return p / f"{chunk_index:08d}.part"


def final_file_path(transfer_id: str, session_id: str, filename: str) -> Path:
    p = _base_storage_dir() / "transfers" / transfer_id / session_id / "final"
    p.mkdir(parents=True, exist_ok=True)
    # Keep filename but avoid folder injection
    safe_name = Path(filename).name
    return p / safe_name


async def save_chunk(upload_file: UploadFile, dest: Path) -> int:
    size = 0
    with dest.open("wb") as out:
        while True:
            data = await upload_file.read(1024 * 1024)
            if not data:
                break
            out.write(data)
            size += len(data)
    return size


def assemble_chunks(dest_file: Path, chunk_files: list[Path]) -> None:
    with dest_file.open("wb") as out:
        for cf in chunk_files:
            with cf.open("rb") as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    out.write(block)