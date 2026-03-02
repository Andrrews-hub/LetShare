"""
Comprehensive test suite for all component functionality.
Tests database, models, CRUD operations, services, utilities, and security.
"""
import sys
import os
import pytest
from datetime import datetime, timedelta

# Add the project root to the path so we can import backend modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from backend.db.session import SessionLocal
from backend.core.config import settings
from backend.core.security import (
    generate_api_key, hash_api_key, verify_api_key,
    generate_session_token, is_token_expired, calculate_token_expiry,
    DeviceAuth, IPWhitelist
)
from backend.service import crypto_service
from backend.utility import validators


# ============================================================================
# Test Class: Database Connection Tests
# ============================================================================
class TestDatabaseConnection:
    """Tests for database connection functionality."""

    def test_engine_connection(self):
        """Test 1: Verify the database engine can connect."""
        from backend.db.session import engine
        try:
            with engine.connect() as conn:
                print(f"[OK] Successfully connected to database")
                assert True
        except Exception as e:
            print(f"[FAIL] Failed to connect to database: {e}")
            assert False, f"Database connection failed: {e}"

    def test_session_creation(self):
        """Test 2: Verify session creation works."""
        try:
            session = SessionLocal()
            session.close()
            assert True
        except Exception as e:
            assert False, f"Session creation failed: {e}"

    def test_database_query(self):
        """Test 3: Execute a simple query."""
        try:
            session = SessionLocal()
            result = session.execute(text("SELECT 1 as test"))
            row = result.fetchone()
            session.close()
            assert row is not None and row[0] == 1
        except Exception as e:
            assert False, f"Query execution failed: {e}"


# ============================================================================
# Test Class: Utility Validators Tests
# ============================================================================
class TestValidators:
    """Tests for utility validator functions."""

    def test_is_valid_device_id(self):
        """Test valid device IDs."""
        assert validators.is_valid_device_id("device-001") == True
        assert validators.is_valid_device_id("device_001") == True
        assert validators.is_valid_device_id("device001") == True
        assert validators.is_valid_device_id("") == False
        assert validators.is_valid_device_id("a" * 65) == False
        assert validators.is_valid_device_id("device@001") == False

    def test_is_valid_filename(self):
        """Test valid filenames."""
        assert validators.is_valid_filename("test.txt") == True
        assert validators.is_valid_filename("my_document.pdf") == True
        assert validators.is_valid_filename("") == False
        assert validators.is_valid_filename("../etc/passwd") == False
        assert validators.is_valid_filename("folder/file.txt") == False
        assert validators.is_valid_filename("folder\\file.txt") == False
        assert validators.is_valid_filename("a" * 256) == False

    def test_is_valid_ip_address(self):
        """Test valid IP addresses."""
        assert validators.is_valid_ip_address("192.168.1.1") == True
        assert validators.is_valid_ip_address("10.0.0.1") == True
        assert validators.is_valid_ip_address("255.255.255.255") == True
        assert validators.is_valid_ip_address("0.0.0.0") == True
        assert validators.is_valid_ip_address("256.1.1.1") == False
        assert validators.is_valid_ip_address("192.168.1") == False
        assert validators.is_valid_ip_address("invalid") == False

    def test_is_valid_port(self):
        """Test valid port numbers."""
        assert validators.is_valid_port(80) == True
        assert validators.is_valid_port(443) == True
        assert validators.is_valid_port(8080) == True
        assert validators.is_valid_port(65535) == True
        assert validators.is_valid_port(0) == False
        assert validators.is_valid_port(65536) == False

    def test_is_valid_mime_type(self):
        """Test valid MIME types."""
        assert validators.is_valid_mime_type("text/plain") == True
        assert validators.is_valid_mime_type("application/pdf") == True
        assert validators.is_valid_mime_type("image/png") == True
        assert validators.is_valid_mime_type("invalid") == False

    def test_is_valid_sha256(self):
        """Test valid SHA256 hashes."""
        valid_hash = "a" * 64
        assert validators.is_valid_sha256(valid_hash) == True
        assert validators.is_valid_sha256("abc") == False
        assert validators.is_valid_sha256("g" * 64) == False

    def test_validate_transfer_size(self):
        """Test transfer size validation."""
        assert validators.validate_transfer_size(1000) == True
        assert validators.validate_transfer_size(0) == True
        assert validators.validate_transfer_size(-1) == False
        assert validators.validate_transfer_size(11 * 1024 * 1024 * 1024) == False

    def test_sanitize_filename(self):
        """Test filename sanitization."""
        # Test basic sanitization
        result = validators.sanitize_filename("test<>file.txt")
        assert isinstance(result, str)
        assert result == "test__file.txt"
        
        # Test whitespace trimming
        result = validators.sanitize_filename("  test.txt  ")
        assert result == "test.txt"
        
        # Test long filename truncation
        long_name = "a" * 300 + ".txt"
        result = validators.sanitize_filename(long_name)
        assert len(result) <= 255
        assert ".txt" in result

    def test_is_valid_token(self):
        """Test token validation."""
        assert validators.is_valid_token("a" * 16) == True
        assert validators.is_valid_token("a" * 128) == True
        assert validators.is_valid_token("") == False
        assert validators.is_valid_token("a" * 15) == False

    def test_validate_pin_code(self):
        """Test PIN code validation."""
        assert validators.validate_pin_code("123456") == True
        assert validators.validate_pin_code("12345") == False
        assert validators.validate_pin_code("1234567") == False
        assert validators.validate_pin_code("abcdef") == False

    def test_is_valid_email(self):
        """Test email validation."""
        assert validators.is_valid_email("test@example.com") == True
        assert validators.is_valid_email("user.name@domain.co.uk") == True
        assert validators.is_valid_email("invalid") == False

    def test_validate_url(self):
        """Test URL validation."""
        assert validators.validate_url("http://example.com") == True
        assert validators.validate_url("https://example.com/path") == True
        assert validators.validate_url("invalid") == False

    def test_is_valid_date_range(self):
        """Test date range validation."""
        start = datetime(2024, 1, 1)
        end = datetime(2024, 12, 31)
        assert validators.is_valid_date_range(start, end) == True
        assert validators.is_valid_date_range(end, start) == False
        assert validators.is_valid_date_range(None, end) == True


# ============================================================================
# Test Class: Security Functions Tests
# ============================================================================
class TestSecurityFunctions:
    """Tests for security utility functions."""

    def test_generate_api_key(self):
        """Test API key generation."""
        key = generate_api_key(32)
        assert len(key) > 0
        assert isinstance(key, str)

    def test_hash_and_verify_api_key(self):
        """Test API key hashing and verification."""
        api_key = "test-api-key-12345"
        hashed = hash_api_key(api_key)
        
        assert "$" in hashed
        assert verify_api_key(api_key, hashed) == True
        assert verify_api_key("wrong-key", hashed) == False

    def test_generate_session_token(self):
        """Test session token generation."""
        token = generate_session_token()
        assert len(token) > 0
        assert isinstance(token, str)

    def test_is_token_expired(self):
        """Test token expiration check."""
        expired = datetime.utcnow() - timedelta(hours=1)
        not_expired = datetime.utcnow() + timedelta(hours=1)
        
        assert is_token_expired(expired) == True
        assert is_token_expired(not_expired) == False

    def test_calculate_token_expiry(self):
        """Test token expiry calculation."""
        expiry = calculate_token_expiry(60)
        assert isinstance(expiry, datetime)
        expected = datetime.utcnow() + timedelta(minutes=60)
        # Allow 2 second tolerance
        assert abs((expiry - expected).total_seconds()) < 2

    def test_device_auth(self):
        """Test device authentication."""
        token = DeviceAuth.generate_device_token("device-001")
        assert "device-001" in token
        
        device_id = DeviceAuth.validate_device_token(token)
        assert device_id == "device-001"
        
        assert DeviceAuth.validate_device_token("invalid") is None

    def test_ip_whitelist(self):
        """Test IP whitelist functionality."""
        whitelist = IPWhitelist()
        
        # Empty whitelist should allow all
        assert whitelist.is_allowed("192.168.1.1") == True
        
        whitelist.add("192.168.1.100")
        assert whitelist.is_allowed("192.168.1.100") == True
        assert whitelist.is_allowed("192.168.1.1") == False
        
        whitelist.remove("192.168.1.100")
        assert whitelist.is_allowed("192.168.1.100") == True
        
        whitelist.clear()
        assert whitelist.is_allowed("192.168.1.1") == True


# ============================================================================
# Test Class: Crypto Service Tests
# ============================================================================
class TestCryptoService:
    """Tests for crypto service functions."""

    def test_generate_token(self):
        """Test token generation."""
        token = crypto_service.generate_token(32)
        assert len(token) > 0

    def test_generate_share_token(self):
        """Test share token generation."""
        token = crypto_service.generate_share_token()
        assert len(token) > 0

    def test_hash_and_verify_password(self):
        """Test password hashing and verification."""
        password = "testpassword123"
        hashed = crypto_service.hash_password(password)
        
        assert "$" in hashed
        assert crypto_service.verify_password(password, hashed) == True
        assert crypto_service.verify_password("wrongpassword", hashed) == False

    def test_compute_bytes_hash(self):
        """Test bytes hash computation."""
        data = b"test data"
        hash1 = crypto_service.compute_bytes_hash(data)
        hash2 = crypto_service.compute_bytes_hash(data)
        
        assert hash1 == hash2
        assert len(hash1) == 64

    def test_encrypt_and_decrypt_data(self):
        """Test data encryption and decryption."""
        data = b"secret message"
        key = crypto_service.generate_aes_key()
        
        ciphertext, nonce = crypto_service.encrypt_data(data, key)
        decrypted = crypto_service.decrypt_data(ciphertext, key, nonce)
        
        assert decrypted == data

    def test_generate_aes_key(self):
        """Test AES key generation."""
        key = crypto_service.generate_aes_key()
        assert len(key) == 32  # 256 bits

    def test_encode_decode_base64(self):
        """Test base64 encoding and decoding."""
        data = b"test data"
        encoded = crypto_service.encode_base64(data)
        decoded = crypto_service.decode_base64(encoded)
        
        assert decoded == data
        assert crypto_service.decode_base64("invalid!!!") is None


# ============================================================================
# Test Class: Endpoints Health Tests
# ============================================================================
class TestEndpoints:
    """Tests for API endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns correct response."""
        from backend.endpoints.health import root
        response = root()
        
        assert response["name"] == "LAN Share API"
        assert response["version"] == "1.0.0"
        assert "docs" in response
        assert "health" in response

    def test_health_endpoint(self):
        """Test health endpoint."""
        from backend.endpoints.health import health
        from backend.db.session import SessionLocal
        
        db = SessionLocal()
        try:
            response = health(db=db)
            assert "status" in response
            assert "db" in response
            assert response["status"] in ["ok", "degraded"]
            assert response["db"] in ["up", "down"]
        finally:
            db.close()


# ============================================================================
# Run all tests
# ============================================================================
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
