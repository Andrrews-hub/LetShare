import sys
import os

# Add the project root to the path so we can import backend modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.db.session import engine, SessionLocal
from backend.core.config import settings


def test_engine_connection():
    """Test 1: Verify the database engine can connect."""
    print("\n--- Test 1: Engine Connection ---")
    try:
        with engine.connect() as conn:
            print(f"[OK] Successfully connected to database: {settings.DATABASE_URL}")
            return True
    except SQLAlchemyError as e:
        print(f"[FAIL] Failed to connect to database: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Unexpected error: {e}")
        return False


def test_session_creation():
    """Test 2: Verify session creation works."""
    print("\n--- Test 2: Session Creation ---")
    try:
        session = SessionLocal()
        print("[OK] Session created successfully")
        session.close()
        return True
    except SQLAlchemyError as e:
        print(f"[FAIL] Failed to create session: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Unexpected error: {e}")
        return False


def test_simple_query():
    """Test 3: Execute a simple query to verify full connectivity."""
    print("\n--- Test 3: Simple Query Execution ---")
    try:
        session = SessionLocal()
        # Execute a simple SELECT query
        result = session.execute(text("SELECT 1 as test"))
        row = result.fetchone()
        session.close()
        
        if row and row[0] == 1:
            print("[OK] Simple query executed successfully")
            return True
        else:
            print("[FAIL] Query returned unexpected result")
            return False
    except SQLAlchemyError as e:
        print(f"[FAIL] Failed to execute query: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Unexpected error: {e}")
        return False


def test_database_info():
    """Test 4: Get and display database information."""
    print("\n--- Test 4: Database Information ---")
    try:
        session = SessionLocal()
        
        # Get database name
        result = session.execute(text("SELECT DATABASE()"))
        db_name = result.fetchone()[0]
        
        # Get MySQL version
        result = session.execute(text("SELECT VERSION()"))
        version = result.fetchone()[0]
        
        session.close()
        
        print(f"[OK] Database Name: {db_name}")
        print(f"[OK] MySQL Version: {version}")
        return True
    except SQLAlchemyError as e:
        print(f"[FAIL] Failed to get database info: {e}")
        return False
    except Exception as e:
        print(f"[FAIL] Unexpected error: {e}")
        return False


def run_all_tests():
    """Run all database connection tests."""
    print("=" * 50)
    print("Database Connection Test Suite")
    print("=" * 50)
    print(f"\nTesting connection to: {settings.DATABASE_URL}")
    
    results = []
    results.append(("Engine Connection", test_engine_connection()))
    results.append(("Session Creation", test_session_creation()))
    results.append(("Simple Query", test_simple_query()))
    results.append(("Database Info", test_database_info()))
    
    print("\n" + "=" * 50)
    print("Test Results Summary")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "PASSED" if result else "FAILED"
        symbol = "[OK]" if result else "[FAIL]"
        print(f"{symbol} {test_name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 50)
    if all_passed:
        print("All tests PASSED! Database connection is working.")
    else:
        print("Some tests FAILED! Please check the database connection.")
    print("=" * 50)
    
    return all_passed


if __name__ == "__main__":
    run_all_tests()
