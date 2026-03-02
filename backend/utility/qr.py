import base64
from typing import Optional, Tuple
from io import BytesIO


def generate_qr_code(data: str, size: int = 300) -> Optional[bytes]:
    """
    Generate a QR code image as bytes.
    
    Args:
        data: The data to encode in the QR code
        size: The size of the QR code image in pixels
    
    Returns:
        PNG image data as bytes, or None if qrcode library not available
    """
    try:
        import qrcode
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img = img.resize((size, size))
        
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()
    except ImportError:
        # qrcode library not installed
        return None


def generate_qr_base64(data: str, size: int = 300) -> Optional[str]:
    """
    Generate a QR code image as base64 string.
    
    Args:
        data: The data to encode in the QR code
        size: The size of the QR code image in pixels
    
    Returns:
        Base64-encoded PNG image data, or None if qrcode library not available
    """
    qr_bytes = generate_qr_code(data, size)
    if qr_bytes:
        return base64.b64encode(qr_bytes).decode()
    return None


def parse_qr_data(data: str) -> dict:
    """
    Parse QR code data into structured format.
    
    Expected formats:
    - pairing:PAIRING_ID:PIN
    - share:SHARE_TOKEN
    - device:DEVICE_ID
    """
    result = {"type": "unknown", "data": data}
    
    if data.startswith("pairing:"):
        parts = data.split(":")
        if len(parts) >= 3:
            result = {
                "type": "pairing",
                "session_id": parts[1],
                "pin": parts[2] if len(parts) > 2 else None
            }
    elif data.startswith("share:"):
        result = {
            "type": "share",
            "token": data.split(":", 1)[1]
        }
    elif data.startswith("device:"):
        result = {
            "type": "device",
            "device_id": data.split(":", 1)[1]
        }
    
    return result


def create_pairing_qr(session_id: str, pin: str) -> Optional[str]:
    """Create QR code data for pairing."""
    return f"pairing:{session_id}:{pin}"


def create_share_qr(token: str) -> str:
    """Create QR code data for sharing."""
    return f"share:{token}"


def create_device_qr(device_id: str) -> str:
    """Create QR code data for device."""
    return f"device:{device_id}"
