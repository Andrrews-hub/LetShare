#!/usr/bin/env python3
"""
Database Migration Script
Creates all schemas/tables in the myshare_db database.
"""

import sys
import os

# Add project root to path (go up two directories from scripts folder)
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from backend.core.config import settings
from backend.db.base import Base

# Import all models to register them with Base
from backend.models.device import Device
from backend.models.file_record import FileRecord
from backend.models.share_link import ShareLink
from backend.models.audit_log import AuditLog
from backend.models.chunk import Chunk, UploadSession
from backend.models.transfer import Transfer, TransferFile
from backend.models.pairing import PairingSession


def create_database_if_not_exists():
    """Create the database if it doesn't exist."""
    # Connect without database to create it
    encoded_password = settings.DB_PASSWORD.replace('@', '%40').replace(':', '%3A')
    base_url = f"mysql+mysqlconnector://{settings.DB_USER}:{encoded_password}@{settings.DB_HOST}:{settings.DB_PORT}"
    temp_engine = create_engine(base_url, echo=False)
    
    with temp_engine.connect() as conn:
        # Check if database exists
        result = conn.execute(text(f"SHOW DATABASES LIKE '{settings.DB_NAME}'"))
        if not result.fetchone():
            print(f"Creating database '{settings.DB_NAME}'...")
            conn.execute(text(f"CREATE DATABASE {settings.DB_NAME}"))
            print(f"Database '{settings.DB_NAME}' created successfully.")
        else:
            print(f"Database '{settings.DB_NAME}' already exists.")
    temp_engine.dispose()


def migrate():
    """Create all tables in the database."""
    print("=" * 60)
    print("Database Migration Script")
    print("=" * 60)
    
    # First, ensure database exists
    print("\n[1/3] Checking database...")
    create_database_if_not_exists()
    
    # Create engine with the database
    print("\n[2/3] Connecting to database...")
    engine = create_engine(
        settings.DATABASE_URL,
        echo=True,  # Show SQL statements
        pool_pre_ping=True,
    )
    
    # Get all model classes
    models = [
        Device,
        FileRecord,
        ShareLink,
        AuditLog,
        Chunk,
        UploadSession,
        Transfer,
        TransferFile,
        PairingSession,
    ]
    
    # Print table list
    print("\n[3/3] Creating tables...")
    print("Tables to be created:")
    for model in models:
        print(f"  - {model.__tablename__}")
    
    # Create all tables
    print("\nExecuting CREATE TABLE statements...")
    Base.metadata.create_all(bind=engine)
    
    # Verify tables were created
    from sqlalchemy import inspect
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    
    print("\n" + "=" * 60)
    print("Migration Complete!")
    print("=" * 60)
    print(f"\nTotal tables created: {len(existing_tables)}")
    print("\nTables in database:")
    for i, table in enumerate(existing_tables, 1):
        print(f"  {i}. {table}")
    
    engine.dispose()
    
    print("\n✓ Database migration completed successfully!")
    return True


def rollback():
    """Drop all tables (rollback)."""
    print("=" * 60)
    print("Database Rollback Script")
    print("=" * 60)
    print("\nWARNING: This will delete ALL data!")
    confirm = input("Are you sure you want to drop all tables? (yes/no): ")
    
    if confirm.lower() != 'yes':
        print("Rollback cancelled.")
        return False
    
    engine = create_engine(settings.DATABASE_URL, echo=True)
    
    print("\nDropping all tables...")
    Base.metadata.drop_all(bind=engine)
    
    engine.dispose()
    
    print("\n✓ All tables dropped successfully!")
    return True


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "rollback":
        rollback()
    else:
        migrate()
