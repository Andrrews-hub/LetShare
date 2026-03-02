from typing import Dict, Set
import logging
from fastapi import WebSocket
from collections import defaultdict

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    WebSocket connection manager for handling real-time notifications.
    Supports subscribing to device and transfer updates.
    """
    
    def __init__(self):
        # Active websocket connections
        self.active_connections: Set[WebSocket] = set()
        # device_id -> set of websockets
        self.device_subscriptions: Dict[str, Set[WebSocket]] = defaultdict(set)
        # transfer_id -> set of websockets
        self.transfer_subscriptions: Dict[str, Set[WebSocket]] = defaultdict(set)
    
    async def connect(self, websocket: WebSocket):
        """Accept a new websocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
    
    async def disconnect(self, websocket: WebSocket):
        """Remove a websocket connection and clean up all subscriptions."""
        self.active_connections.discard(websocket)
        
        # Remove from device subscriptions
        for device_id in list(self.device_subscriptions.keys()):
            self.device_subscriptions[device_id].discard(websocket)
            if not self.device_subscriptions[device_id]:
                del self.device_subscriptions[device_id]
        
        # Remove from transfer subscriptions
        for transfer_id in list(self.transfer_subscriptions.keys()):
            self.transfer_subscriptions[transfer_id].discard(websocket)
            if not self.transfer_subscriptions[transfer_id]:
                del self.transfer_subscriptions[transfer_id]
    
    async def subscribe_device(self, websocket: WebSocket, device_id: str):
        """Subscribe websocket to device-specific updates."""
        self.device_subscriptions[device_id].add(websocket)
    
    async def subscribe_transfer(self, websocket: WebSocket, transfer_id: str):
        """Subscribe websocket to transfer-specific updates."""
        self.transfer_subscriptions[transfer_id].add(websocket)
    
    async def unsubscribe_transfer(self, websocket: WebSocket, transfer_id: str):
        """Unsubscribe websocket from transfer-specific updates."""
        self.transfer_subscriptions[transfer_id].discard(websocket)
        if not self.transfer_subscriptions[transfer_id]:
            del self.transfer_subscriptions[transfer_id]
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific websocket."""
        if websocket in self.active_connections:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.warning(f"Failed to send message to websocket: {type(e).__name__}: {e}")
                await self.disconnect(websocket)
    
    async def broadcast_to_device(self, device_id: str, message: str):
        """Broadcast a message to all websockets subscribed to a device."""
        disconnected = []
        for websocket in self.device_subscriptions.get(device_id, set()):
            try:
                await self.send_personal_message(message, websocket)
            except Exception as e:
                logger.warning(f"Error broadcasting to device {device_id}: {type(e).__name__}: {e}")
                disconnected.append(websocket)
        # Clean up disconnected websockets
        for ws in disconnected:
            await self.disconnect(ws)
    
    async def broadcast_to_transfer(self, transfer_id: str, message: str):
        """Broadcast a message to all websockets subscribed to a transfer."""
        disconnected = []
        for websocket in self.transfer_subscriptions.get(transfer_id, set()):
            try:
                await self.send_personal_message(message, websocket)
            except Exception as e:
                logger.warning(f"Error broadcasting to transfer {transfer_id}: {type(e).__name__}: {e}")
                disconnected.append(websocket)
        # Clean up disconnected websockets
        for ws in disconnected:
            await self.disconnect(ws)


# Global instance
ws_manager = ConnectionManager()
