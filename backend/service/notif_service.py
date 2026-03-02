import sys
import os

# Add project root to Python path BEFORE any backend imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)

from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class NotificationType(str, Enum):
    """Notification types."""
    TRANSFER_REQUEST = "transfer_request"
    TRANSFER_ACCEPTED = "transfer_accepted"
    TRANSFER_REJECTED = "transfer_rejected"
    TRANSFER_COMPLETE = "transfer_complete"
    TRANSFER_FAILED = "transfer_failed"
    PAIRING_REQUEST = "pairing_request"
    PAIRING_ACCEPTED = "pairing_accepted"
    PAIRING_REJECTED = "pairing_rejected"
    DEVICE_ONLINE = "device_online"
    DEVICE_OFFLINE = "device_offline"
    SHARE_ACCESSED = "share_accessed"


class Notification:
    """Represents a notification."""

    def __init__(
        self,
        notification_id: str,
        notification_type: NotificationType,
        title: str,
        message: str,
        device_id: str,
        sender_device_id: Optional[str] = None,
        data: Optional[Dict] = None,
        read: bool = False,
        created_at: Optional[datetime] = None
    ):
        self.notification_id = notification_id
        self.notification_type = notification_type
        self.title = title
        self.message = message
        self.device_id = device_id
        self.sender_device_id = sender_device_id
        self.data = data or {}
        self.read = read
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> Dict:
        """Convert notification to dictionary."""
        return {
            "notification_id": self.notification_id,
            "type": self.notification_type.value,
            "title": self.title,
            "message": self.message,
            "device_id": self.device_id,
            "sender_device_id": self.sender_device_id,
            "data": self.data,
            "read": self.read,
            "created_at": self.created_at.isoformat()
        }


class NotificationService:
    """Service for managing notifications."""

    def __init__(self):
        self._notifications: Dict[str, List[Notification]] = {}

    def add_notification(
        self,
        device_id: str,
        notification_type: NotificationType,
        title: str,
        message: str,
        sender_device_id: Optional[str] = None,
        data: Optional[Dict] = None
    ) -> Notification:
        """Add a new notification for a device."""
        import secrets
        notification_id = secrets.token_urlsafe(16)

        notification = Notification(
            notification_id=notification_id,
            notification_type=notification_type,
            title=title,
            message=message,
            device_id=device_id,
            sender_device_id=sender_device_id,
            data=data
        )

        if device_id not in self._notifications:
            self._notifications[device_id] = []

        self._notifications[device_id].insert(0, notification)
        return notification

    def get_notifications(
        self,
        device_id: str,
        limit: int = 50,
        unread_only: bool = False
    ) -> List[Notification]:
        """Get notifications for a device."""
        notifications = self._notifications.get(device_id, [])
        if unread_only:
            notifications = [n for n in notifications if not n.read]
        return notifications[:limit]

    def mark_as_read(self, device_id: str, notification_id: str) -> bool:
        """Mark a notification as read."""
        notifications = self._notifications.get(device_id, [])
        for notification in notifications:
            if notification.notification_id == notification_id:
                notification.read = True
                return True
        return False

    def mark_all_as_read(self, device_id: str) -> int:
        """Mark all notifications as read for a device."""
        notifications = self._notifications.get(device_id, [])
        count = 0
        for notification in notifications:
            if not notification.read:
                notification.read = True
                count += 1
        return count

    def delete_notification(self, device_id: str, notification_id: str) -> bool:
        """Delete a notification."""
        notifications = self._notifications.get(device_id, [])
        for i, notification in enumerate(notifications):
            if notification.notification_id == notification_id:
                del notifications[i]
                return True
        return False

    def clear_notifications(self, device_id: str) -> int:
        """Clear all notifications for a device."""
        count = len(self._notifications.get(device_id, []))
        self._notifications[device_id] = []
        return count

    def get_unread_count(self, device_id: str) -> int:
        """Get count of unread notifications."""
        notifications = self._notifications.get(device_id, [])
        return sum(1 for n in notifications if not n.read)


# Singleton instance
_notification_service: Optional[NotificationService] = None


def get_notification_service() -> NotificationService:
    """Get the global notification service instance."""
    global _notification_service
    if _notification_service is None:
        _notification_service = NotificationService()
    return _notification_service
