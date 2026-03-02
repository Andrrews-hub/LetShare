import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

import socket
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta


# UDP broadcast port for device discovery
DISCOVERY_PORT = 45678
DISCOVERY_BROADCAST_INTERVAL = 5  # seconds
DISCOVERY_MESSAGE = b"LANSHERE"


class DiscoveryService:
    """Service for discovering devices on the local network."""

    def __init__(self):
        self.known_devices: Dict[str, Dict] = {}
        self._socket: Optional[socket.socket] = None

    def start_discovery(self, device_id: str, device_name: str, ip_address: str):
        """Start broadcasting device presence."""
        # In a real implementation, this would start a background task
        # that periodically broadcasts device info via UDP
        self._register_device(device_id, device_name, ip_address)

    def stop_discovery(self, device_id: str):
        """Stop broadcasting device presence."""
        if device_id in self.known_devices:
            del self.known_devices[device_id]

    def _register_device(self, device_id: str, device_name: str, ip_address: str):
        """Register a device in the local discovery cache."""
        self.known_devices[device_id] = {
            "device_id": device_id,
            "name": device_name,
            "ip_address": ip_address,
            "last_seen": datetime.utcnow()
        }

    def get_nearby_devices(self, exclude_device_id: Optional[str] = None) -> List[Dict]:
        """Get list of nearby devices (cached)."""
        now = datetime.utcnow()
        devices = []
        for device_id, info in self.known_devices.items():
            # Filter out devices not seen in the last 30 seconds
            if (now - info["last_seen"]) < timedelta(seconds=30):
                if exclude_device_id and device_id == exclude_device_id:
                    continue
                devices.append(info)
        return devices

    def refresh_device(self, device_id: str, ip_address: str):
        """Refresh a device's last seen timestamp."""
        if device_id in self.known_devices:
            self.known_devices[device_id]["last_seen"] = datetime.utcnow()
            self.known_devices[device_id]["ip_address"] = ip_address

    def handle_discovery_broadcast(self, data: bytes, address: tuple) -> Optional[Dict]:
        """Handle incoming discovery broadcast."""
        try:
            # Parse the discovery message
            # Format: LANSHERE|<device_id>|<device_name>
            if data.startswith(DISCOVERY_MESSAGE):
                parts = data.decode().split("|")
                if len(parts) >= 3:
                    device_id = parts[1]
                    device_name = parts[2]
                    return {
                        "device_id": device_id,
                        "name": device_name,
                        "ip_address": address[0],
                        "last_seen": datetime.utcnow()
                    }
        except (UnicodeDecodeError, IndexError):
            pass
        return None


# Singleton instance
_discovery_service: Optional[DiscoveryService] = None


def get_discovery_service() -> DiscoveryService:
    """Get the global discovery service instance."""
    global _discovery_service
    if _discovery_service is None:
        _discovery_service = DiscoveryService()
    return _discovery_service


async def scan_network_ports(host: str, ports: List[int] = [8000]) -> Dict[int, bool]:
    """Scan common ports to find LAN Share servers."""
    open_ports = {}
    for port in ports:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=2.0
            )
            writer.close()
            await writer.wait_closed()
            open_ports[port] = True
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
            open_ports[port] = False
    return open_ports


def get_local_ip() -> str:
    """Get the local IP address of the machine."""
    try:
        # Create a socket to determine the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except OSError:
        return "127.0.0.1"
