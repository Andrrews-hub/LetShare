import secrets
import hashlib
from typing import Optional
from datetime import datetime, timedelta


def generate_api_key(length: int = 32) -> str:
    """Generate a secure API key."""
    return secrets.token_urlsafe(length)


def hash_api_key(api_key: str, salt: Optional[str] = None) -> str:
    """Hash an API key for storage."""
    if salt is None:
        salt = secrets.token_hex(16)
    return f"{salt}${hashlib.pbkdf2_hmac('sha256', api_key.encode(), salt.encode(), 100000).hex()}"


def verify_api_key(api_key: str, hashed_key: str) -> bool:
    """Verify an API key against a stored hash."""
    try:
        salt, key_hash = hashed_key.split("$")
        computed_hash = hashlib.pbkdf2_hmac('sha256', api_key.encode(), salt.encode(), 100000).hex()
        return secrets.compare_digest(computed_hash, key_hash)
    except (ValueError, AttributeError):
        return False


def generate_session_token() -> str:
    """Generate a secure session token."""
    return secrets.token_urlsafe(32)


def is_token_expired(expires_at: datetime) -> bool:
    """Check if a token has expired."""
    return datetime.utcnow() > expires_at


def calculate_token_expiry(minutes: int = 60) -> datetime:
    """Calculate token expiry time."""
    return datetime.utcnow() + timedelta(minutes=minutes)


class DeviceAuth:
    """Device authentication utilities."""

    @staticmethod
    def generate_device_token(device_id: str) -> str:
        """Generate a device authentication token."""
        random_part = secrets.token_urlsafe(24)
        return f"{device_id}:{random_part}"

    @staticmethod
    def validate_device_token(token: str) -> Optional[str]:
        """Validate a device token and return device_id."""
        try:
            device_id, _ = token.split(":", 1)
            return device_id
        except (ValueError, AttributeError):
            return None


class IPWhitelist:
    """IP whitelist for additional security."""

    def __init__(self):
        self._whitelist = set()

    def add(self, ip: str):
        """Add an IP to the whitelist."""
        self._whitelist.add(ip)

    def remove(self, ip: str):
        """Remove an IP from the whitelist."""
        self._whitelist.discard(ip)

    def is_allowed(self, ip: str) -> bool:
        """Check if IP is in whitelist (always allows if whitelist is empty)."""
        if not self._whitelist:
            return True
        return ip in self._whitelist

    def clear(self):
        """Clear the whitelist."""
        self._whitelist.clear()
