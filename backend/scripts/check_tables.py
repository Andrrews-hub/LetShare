#!/usr/bin/env python3
"""Script to check if tables exist in myshare_db database."""

import sys
import os

# Add project root to path (go up two directories from scripts folder)
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy import inspect
from backend.db.session import engine


def check_tables():
    """Inspect database and list all tables."""
    inspector = inspect(engine)
    
    try:
        tables = inspector.get_table_names()
        
        if tables:
            print(f"Found {len(tables)} table(s) in myshare_db:")
            for i, table in enumerate(tables, 1):
                print(f"  {i}. {table}")
        else:
            print("No tables found in myshare_db")
            
        return tables
        
    except Exception as e:
        print(f"Error checking tables: {e}")
        return []


if __name__ == "__main__":
    check_tables()
