import sys
from pathlib import Path

# Add the parent directory to sys.path to enable absolute imports
backend_path = Path(__file__).resolve().parent.parent.parent
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from typing import Generator
from sqlalchemy.orm import Session
from backend.db.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
