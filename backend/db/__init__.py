import os
import sys

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from .session import engine
from .base import Base


def init_db() -> None:
    # Import models here to avoid circular imports
    from backend.models.device import Device  
    from backend.models.pairing import PairingSession
    from backend.models.transfer import Transfer, TransferFile
    from backend.models.chunk import UploadSession  
    from backend.models.chunk import Chunk
    from backend.models.audit_log import AuditLog
    from backend.models.file_record import FileRecord
    from backend.models.share_link import ShareLink
    Base.metadata.create_all(bind=engine)
