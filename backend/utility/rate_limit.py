import time
from typing import Dict, Optional, Tuple
from collections import defaultdict
import threading


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self):
        self._requests: Dict[str, list] = defaultdict(list)
        self._lock = threading.Lock()

    def is_allowed(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> Tuple[bool, int]:
        """
        Check if a request is allowed based on rate limit.
        
        Args:
            key: Identifier for the rate limit (e.g., IP address, device ID)
            max_requests: Maximum number of requests allowed in the window
            window_seconds: Time window in seconds
        
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        now = time.time()
        window_start = now - window_seconds

        with self._lock:
            # Clean up old requests
            self._requests[key] = [
                ts for ts in self._requests[key]
                if ts > window_start
            ]

            # Check if allowed
            if len(self._requests[key]) < max_requests:
                self._requests[key].append(now)
                remaining = max_requests - len(self._requests[key])
                return True, remaining
            else:
                return False, 0

    def get_remaining(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> int:
        """Get remaining requests for a key."""
        now = time.time()
        window_start = now - window_seconds

        with self._lock:
            self._requests[key] = [
                ts for ts in self._requests[key]
                if ts > window_start
            ]
            return max(0, max_requests - len(self._requests[key]))

    def reset(self, key: str):
        """Reset rate limit for a key."""
        with self._lock:
            if key in self._requests:
                del self._requests[key]

    def clear(self):
        """Clear all rate limits."""
        with self._lock:
            self._requests.clear()


# Singleton instance
_rate_limiter: Optional[RateLimiter] = None


def get_rate_limiter() -> RateLimiter:
    """Get the global rate limiter instance."""
    global _rate_limiter
    if _rate_limiter is None:
        _rate_limiter = RateLimiter()
    return _rate_limiter


def check_rate_limit(
    key: str,
    max_requests: int = 100,
    window_seconds: int = 60
) -> bool:
    """
    Simple rate limit check.
    
    Returns True if request is allowed, False otherwise.
    """
    limiter = get_rate_limiter()
    allowed, _ = limiter.is_allowed(key, max_requests, window_seconds)
    return allowed


class DeviceRateLimit:
    """Rate limiter specifically for device-based rate limiting."""

    # Default rate limits
    DEFAULT_TRANSFER_REQUESTS = 10  # per minute
    DEFAULT_PAIRING_REQUESTS = 5   # per minute
    DEFAULT_API_REQUESTS = 100     # per minute

    @staticmethod
    def check_transfer_request(device_id: str) -> bool:
        """Check if device can make a transfer request."""
        return check_rate_limit(
            f"transfer:{device_id}",
            DeviceRateLimit.DEFAULT_TRANSFER_REQUESTS,
            60
        )

    @staticmethod
    def check_pairing_request(device_id: str) -> bool:
        """Check if device can make a pairing request."""
        return check_rate_limit(
            f"pairing:{device_id}",
            DeviceRateLimit.DEFAULT_PAIRING_REQUESTS,
            60
        )

    @staticmethod
    def check_api_request(device_id: str) -> bool:
        """Check if device can make an API request."""
        return check_rate_limit(
            f"api:{device_id}",
            DeviceRateLimit.DEFAULT_API_REQUESTS,
            60
        )
