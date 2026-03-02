import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy.orm import Session
from backend.models.transfer import TransferFile


def bulk_create(db: Session, transfer_id: int, files: list[dict]) -> list[TransferFile]:
    """
    Create multiple transfer files associated with a transfer.
    
    Args:
        db: Database session
        transfer_id: The ID of the transfer to associate files with
        files: List of file dictionaries with keys: filename, mime_type, size_bytes, sha256
    
    Returns:
        List of created TransferFile objects
    """
    transfer_files = []
    for file_data in files:
        tf = TransferFile(
            transfer_id=transfer_id,
            filename=file_data.get("filename", ""),
            mime_type=file_data.get("mime_type", "application/octet-stream"),
            size_bytes=file_data.get("size_bytes", 0),
            sha256=file_data.get("sha256", ""),
        )
        transfer_files.append(tf)
    
    db.add_all(transfer_files)
    db.commit()
    
    for tf in transfer_files:
        db.refresh(tf)
    
    return transfer_files
