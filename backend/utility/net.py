import socket
import struct
import ipaddress
from typing import List, Optional, Tuple


def get_local_ip() -> str:
    """Get the local IP address of the machine."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except OSError:
        return "127.0.0.1"


def get_broadcast_address(local_ip: str, netmask: str = "255.255.255.0") -> str:
    """Calculate the broadcast address for a network."""
    ip = ipaddress.IPv4Address(local_ip)
    net = ipaddress.IPv4Network(f"{local_ip}/{netmask}", strict=False)
    return str(net.broadcast_address)


def is_valid_ip(ip: str) -> bool:
    """Check if a string is a valid IPv4 address."""
    try:
        ipaddress.IPv4Address(ip)
        return True
    except ipaddress.AddressValueError:
        return False


def is_private_ip(ip: str) -> bool:
    """Check if an IP address is private (RFC 1918)."""
    try:
        ip_obj = ipaddress.IPv4Address(ip)
        return ip_obj.is_private
    except ipaddress.AddressValueError:
        return False


def get_network_info(ip: str, netmask: str = "255.255.255.0") -> dict:
    """Get network information for an IP address."""
    try:
        network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
        return {
            "ip": ip,
            "netmask": netmask,
            "network": str(network.network_address),
            "broadcast": str(network.broadcast_address),
            "num_addresses": network.num_addresses,
            "prefix_length": network.prefixlen
        }
    except (ipaddress.AddressValueError, ValueError) as e:
        return {"error": str(e)}


def parse_ip_port(host: str) -> Tuple[str, int]:
    """Parse host:port string into IP and port."""
    if ":" in host:
        parts = host.rsplit(":", 1)
        return parts[0], int(parts[1])
    return host, 80


def get_all_local_ips() -> List[str]:
    """Get all local IP addresses on the machine."""
    ips = []
    try:
        hostname = socket.gethostname()
        addresses = socket.getaddrinfo(hostname, None)
        for addr in addresses:
            if addr[0] == socket.AF_INET:  # IPv4
                ip = addr[4][0]
                if ip not in ips:
                    ips.append(ip)
    except socket.gaierror:
        pass
    
    # Add default local IP as fallback
    if not ips:
        ips.append(get_local_ip())
    
    return ips


def port_is_open(host: str, port: int, timeout: float = 1.0) -> bool:
    """Check if a port is open on a host."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except (socket.error, OSError):
        return False


def get_free_port(start_port: int = 8000, max_attempts: int = 100) -> int:
    """Find a free port starting from start_port."""
    for port in range(start_port, start_port + max_attempts):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.bind(("", port))
            sock.close()
            return port
        except OSError:
            continue
    raise RuntimeError("Could not find a free port")
