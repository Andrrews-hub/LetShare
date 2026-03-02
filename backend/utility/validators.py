import re
from typing import Optional
from datetime import datetime


def is_valid_device_id(device_id: str) -> bool:
    """Check if device ID is valid."""
    if not device_id or len(device_id) > 64:
        return False
    # Allow alphanumeric, dash, underscore
    return bool(re.match(r'^[a-zA-Z0-9_-]+$', device_id))


def is_valid_filename(filename: str) -> bool:
    """Check if filename is valid."""
    if not filename or len(filename) > 255:
        return False
    # Basic filename validation - no path traversal
    return ".." not in filename and "/" not in filename and "\\" not in filename


def is_valid_ip_address(ip: str) -> bool:
    """Check if string is a valid IPv4 address."""
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    parts = ip.split(".")
    return all(0 <= int(part) <= 255 for part in parts)


def is_valid_port(port: int) -> bool:
    """Check if port number is valid."""
    return 1 <= port <= 65535


def is_valid_mime_type(mime_type: str) -> bool:
    """Check if MIME type is valid."""
    pattern = r'^[a-z]+/[a-z0-9._+-]+$'
    return bool(re.match(pattern, mime_type.lower()))


def is_valid_sha256(hash_value: str) -> bool:
    """Check if string is a valid SHA256 hash."""
    return bool(re.match(r'^[a-fA-F0-9]{64}$', hash_value))


def validate_transfer_size(size_bytes: int, max_size: int = 10 * 1024 * 1024 * 1024) -> bool:
    """Check if transfer size is within allowed limits (default 10GB)."""
    return 0 <= size_bytes <= max_size


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename by removing invalid characters."""
    # Remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    # Limit length
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        max_name_len = 255 - len(ext) - 1
        filename = name[:max_name_len] + ('.' + ext if ext else '')
    return filename or "unnamed"


def is_valid_token(token: str, min_length: int = 16, max_length: int = 128) -> bool:
    """Check if token is valid."""
    if not token:
        return False
    return min_length <= len(token) <= max_length


def validate_pin_code(pin: str, length: int = 6) -> bool:
    """Validate PIN code (digits only)."""
    return bool(re.match(r'^\d{' + str(length) + '}$', pin))


def is_valid_email(email: str) -> bool:
    """Check if email is valid."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Check if URL is valid."""
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def is_valid_date_range(start: Optional[datetime], end: Optional[datetime]) -> bool:
    """Check if date range is valid."""
    if start is None or end is None:
        return True
    return start <= end
