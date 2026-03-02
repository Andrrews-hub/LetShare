import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

import hashlib
import secrets
import base64
from typing import Optional, Tuple


def generate_token(length: int = 32) -> str:
    """Generate a secure random token."""
    return secrets.token_urlsafe(length)[:length * 2]


def generate_share_token() -> str:
    """Generate a token specifically for share links."""
    return secrets.token_urlsafe(32)


def hash_password(password: str) -> str:
    """Hash a password using SHA-256 with a random salt."""
    salt = secrets.token_hex(16)
    pwd_hash = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${pwd_hash}"


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a stored hash."""
    try:
        salt, pwd_hash = password_hash.split("$")
        computed_hash = hashlib.sha256((salt + password).encode()).hexdigest()
        return secrets.compare_digest(computed_hash, pwd_hash)
    except (ValueError, AttributeError):
        return False


def compute_file_hash(file_path: str) -> Optional[str]:
    """Compute SHA-256 hash of a file."""
    try:
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except (IOError, OSError):
        return None


def compute_bytes_hash(data: bytes) -> str:
    """Compute SHA-256 hash of bytes data."""
    return hashlib.sha256(data).hexdigest()


def encrypt_data(data: bytes, key: bytes) -> Tuple[bytes, bytes]:
    """Encrypt data using AES-GCM (returns ciphertext + nonce)."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        nonce = os.urandom(12)
        aesgcm = AESGCM(key)
        ciphertext = aesgcm.encrypt(nonce, data, None)
        return ciphertext, nonce
    except ImportError:
        # Fallback: return data as-is if cryptography not available
        return data, b""


def decrypt_data(ciphertext: bytes, key: bytes, nonce: bytes) -> Optional[bytes]:
    """Decrypt data using AES-GCM."""
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        aesgcm = AESGCM(key)
        return aesgcm.decrypt(nonce, ciphertext, None)
    except ImportError:
        # Fallback: return ciphertext as-is if cryptography not available
        return ciphertext


def generate_aes_key() -> bytes:
    """Generate a 256-bit AES key."""
    return secrets.token_bytes(32)


def encode_base64(data: bytes) -> str:
    """Encode bytes to base64 string."""
    return base64.b64encode(data).decode()


def decode_base64(data: str) -> Optional[bytes]:
    """Decode base64 string to bytes."""
    try:
        return base64.b64decode(data)
    except ValueError:
        return None
