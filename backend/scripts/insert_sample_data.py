#!/usr/bin/env python3
"""
Script to insert sample data into all database tables.
Run this script from the backend directory.
"""

import os
import sys
from datetime import datetime, timedelta

# Add project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from backend.core.config import settings


def create_sample_data():
    """Insert sample data into all tables."""
    
    # Create database connection
    engine = create_engine(settings.DATABASE_URL, echo=False)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    try:
        print("Starting to insert sample data...")
        
        # Clean up existing data first (in reverse order of dependencies)
        print("\n--- Cleaning up existing data ---")
        session.execute(text("DELETE FROM chunks"))
        session.execute(text("DELETE FROM upload_sessions"))
        session.execute(text("DELETE FROM transfer_files"))
        session.execute(text("DELETE FROM transfers"))
        session.execute(text("DELETE FROM pairing_sessions"))
        session.execute(text("DELETE FROM share_links"))
        session.execute(text("DELETE FROM audit_logs"))
        # Handle self-referencing foreign key in file_records
        session.execute(text("UPDATE file_records SET parent_id = NULL"))
        session.execute(text("DELETE FROM file_records"))
        session.execute(text("DELETE FROM devices"))
        session.commit()
        print("Cleaned up existing data")
        
        # ===================
        # Insert Devices
        # ===================
        print("\n--- Inserting Devices ---")
        
        session.execute(text("""
            INSERT INTO devices (device_id, name, ip_address, is_trusted, is_blocked)
            VALUES 
            ('device-laptop-001', 'My Laptop', '192.168.1.100', 1, 0),
            ('device-phone-001', 'My Phone', '192.168.1.101', 1, 0),
            ('device-tablet-001', 'Tablet', '192.168.1.102', 0, 0),
            ('device-desktop-001', 'Desktop PC', '192.168.1.103', 1, 0)
        """))
        session.commit()
        
        # Get device IDs
        result = session.execute(text("SELECT id, device_id FROM devices ORDER BY id"))
        devices = {row[1]: row[0] for row in result}
        print(f"Inserted devices with IDs: {list(devices.values())}")
        
        # ===================
        # Insert File Records
        # ===================
        print("\n--- Inserting File Records ---")
        
        session.execute(text("""
            INSERT INTO file_records (device_id, filename, mime_type, size_bytes, sha256, relative_path, is_directory, parent_id, thumbnail_path, last_accessed_at)
            VALUES 
            (:device1_id, 'document.pdf', 'application/pdf', 2048576, 'abc123def456abc789', '/documents/document.pdf', 0, NULL, '', NULL),
            (:device1_id, 'photo.jpg', 'image/jpeg', 3145728, 'def456abc123ghi789', '/photos/photo.jpg', 0, NULL, '', NULL),
            (:device1_id, 'music.mp3', 'audio/mpeg', 5242880, 'ghi789abc123def456', '/music/music.mp3', 0, NULL, '', NULL),
            (:device1_id, 'projects', 'application/octet-stream', 0, '', '/projects', 1, NULL, '', NULL),
            (:device1_id, 'readme.txt', 'text/plain', 4096, 'jkl012mno345pqr678', '/projects/readme.txt', 0, NULL, '', NULL),
            (:device2_id, 'screenshot.png', 'image/png', 1048576, 'stu901vwx234yza567', '/screenshots/screenshot.png', 0, NULL, '', NULL)
        """), {
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001']
        })
        session.commit()
        
        # Get file IDs
        result = session.execute(text("SELECT id, filename FROM file_records ORDER BY id"))
        files = {row[1]: row[0] for row in result}
        print(f"Inserted file records with IDs: {list(files.values())}")
        
        # Update parent_id for readme.txt (it's in projects folder)
        result = session.execute(text("SELECT id FROM file_records WHERE filename = 'projects'"))
        projects_row = result.fetchone()
        if projects_row:
            projects_id = projects_row[0]
            session.execute(text("UPDATE file_records SET parent_id = :projects_id WHERE filename = 'readme.txt'"), 
                           {"projects_id": projects_id})
            session.commit()
        
        # ===================
        # Insert Share Links
        # ===================
        print("\n--- Inserting Share Links ---")
        
        expires = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
        
        session.execute(text("""
            INSERT INTO share_links (token, owner_device_id, file_record_id, transfer_id, allow_download, allow_upload, password_hash, expires_at, max_accesses, access_count, is_active, title)
            VALUES 
            ('share_abc123def456', :device1_id, :file1_id, NULL, 1, 0, '', :expires, NULL, 0, 1, 'Share Document'),
            ('share_ghi789jkl012', :device2_id, :screenshot_id, NULL, 1, 1, '$2b$12$hashedpasswordplaceholder', NULL, 10, 3, 1, 'Share Photos')
        """), {
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001'],
            "file1_id": files['document.pdf'],
            "screenshot_id": files['screenshot.png'],
            "expires": expires
        })
        session.commit()
        
        print("Inserted share links")
        
        # ===================
        # Insert Audit Logs
        # ===================
        print("\n--- Inserting Audit Logs ---")
        
        session.execute(text("""
            INSERT INTO audit_logs (action_type, actor_device_id, target_device_id, reference_id, details, status, ip_address)
            VALUES 
            ('transfer', :device1_id, :device2_id, NULL, '{"action": "file_sent", "filename": "document.pdf"}', 'success', '192.168.1.100'),
            ('pairing', :device1_id, :device3_id, NULL, '{"action": "pairing_requested", "device_name": "Tablet"}', 'success', '192.168.1.100'),
            ('share', :device1_id, NULL, NULL, '{"action": "share_created", "token": "share_abc123def456"}', 'success', '192.168.1.100'),
            ('auth', :device1_id, NULL, NULL, '{"action": "login_success"}', 'success', '192.168.1.100')
        """), {
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001'],
            "device3_id": devices['device-tablet-001']
        })
        session.commit()
        
        print("Inserted audit logs")
        
        # ===================
        # Insert Pairing Sessions
        # ===================
        print("\n--- Inserting Pairing Sessions ---")
        
        expires_5min = (datetime.now() + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
        
        session.execute(text("""
            INSERT INTO pairing_sessions (session_id, pin_code, requester_device_id, receiver_device_id, is_accepted, is_rejected, expires_at)
            VALUES 
            ('pair_session_abc123', '123456', :device1_id, :device2_id, 1, 0, :expires),
            ('pair_session_def456', '789012', :device3_id, :device1_id, 0, 0, :expires)
        """), {
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001'],
            "device3_id": devices['device-tablet-001'],
            "expires": expires_5min
        })
        session.commit()
        
        print("Inserted pairing sessions")
        
        # ===================
        # Insert Transfers
        # ===================
        print("\n--- Inserting Transfers ---")
        
        session.execute(text("""
            INSERT INTO transfers (transfer_id, sender_device_id, receiver_device_id, is_accepted, is_rejected, is_cancelled)
            VALUES 
            ('transfer_abc123', :device1_id, :device2_id, 1, 0, 0),
            ('transfer_def456', :device2_id, :device1_id, 0, 0, 1),
            ('transfer_backup', :device1_id, :device1_id, 1, 0, 0)
        """), {
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001']
        })
        session.commit()
        
        # Get transfer IDs
        result = session.execute(text("SELECT id, transfer_id FROM transfers ORDER BY id"))
        transfers = {row[1]: row[0] for row in result}
        print(f"Inserted transfers with IDs: {list(transfers.values())}")
        
        # ===================
        # Insert Transfer Files
        # ===================
        print("\n--- Inserting Transfer Files ---")
        
        session.execute(text("""
            INSERT INTO transfer_files (transfer_id, filename, mime_type, size_bytes, sha256)
            VALUES 
            (:transfer1_id, 'video.mp4', 'video/mp4', 104857600, 'video_file_sha256_hash'),
            (:transfer1_id, 'notes.txt', 'text/plain', 8192, 'notes_file_sha256_hash'),
            (:transfer_backup_id, 'backup.zip', 'application/zip', 524288000, 'backup_file_sha256_hash')
        """), {
            "transfer1_id": transfers['transfer_abc123'],
            "transfer_backup_id": transfers['transfer_backup']
        })
        session.commit()
        
        # Get transfer_file IDs
        result = session.execute(text("SELECT id, filename FROM transfer_files ORDER BY id"))
        transfer_files = {row[1]: row[0] for row in result}
        print(f"Inserted transfer files with IDs: {list(transfer_files.values())}")
        
        # ===================
        # Insert Upload Sessions
        # ===================
        print("\n--- Inserting Upload Sessions ---")
        
        session.execute(text("""
            INSERT INTO upload_sessions (session_id, transfer_id, transfer_file_id, uploader_device_id, filename, total_bytes, chunk_size, total_chunks, bytes_received, project_root, is_finalized)
            VALUES 
            (:session_video_id, :transfer1_id, :video_file_id, :device2_id, 'video.mp4', 104857600, 1048576, 100, 52428800, '/uploads', 0),
            (:session_backup_id, :transfer_backup_id, :backup_file_id, :device1_id, 'backup.zip', 524288000, 2097152, 250, 524288000, '/backups', 1)
        """), {
            "session_video_id": "upload_session_abc123",
            "session_backup_id": "upload_session_def456",
            "transfer1_id": transfers['transfer_abc123'],
            "transfer_backup_id": transfers['transfer_backup'],
            "video_file_id": transfer_files['video.mp4'],
            "backup_file_id": transfer_files['backup.zip'],
            "device1_id": devices['device-laptop-001'],
            "device2_id": devices['device-phone-001']
        })
        session.commit()
        
        # Get upload session IDs
        result = session.execute(text("SELECT id, session_id FROM upload_sessions ORDER BY id"))
        upload_sessions = {row[1]: row[0] for row in result}
        print(f"Inserted upload sessions with IDs: {list(upload_sessions.values())}")
        
        # ===================
        # Insert Chunks
        # ===================
        print("\n--- Inserting Chunks ---")
        
        session.execute(text("""
            INSERT INTO chunks (upload_session_id, chunk_index, size_bytes, stored_path, is_received)
            VALUES 
            (:session_id, 0, 1048576, '/storage/chunks/upload_session_abc123/chunk_0.dat', 1),
            (:session_id, 1, 1048576, '/storage/chunks/upload_session_abc123/chunk_1.dat', 1),
            (:session_id, 2, 1048576, '/storage/chunks/upload_session_abc123/chunk_2.dat', 0)
        """), {
            "session_id": upload_sessions['upload_session_abc123']
        })
        session.commit()
        
        print("Inserted chunks")
        
        print("\n=== Sample data insertion completed successfully! ===")
        
    except Exception as e:
        print(f"\nError inserting sample data: {e}")
        session.rollback()
        raise
    finally:
        session.close()
        engine.dispose()


if __name__ == "__main__":
    create_sample_data()
