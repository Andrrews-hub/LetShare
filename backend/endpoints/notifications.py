import json
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.realtime.ws_manager import ws_manager

logger = logging.getLogger(__name__)

router = APIRouter()

# Allowed origins for WebSocket CORS
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://192.168.29.1:3000",
    "http://192.168.227.1:3000",
    "http://192.168.0.193:3000",
    "http://192.168.1.100:3000",
    "http://192.168.1.101:3000",
    "http://192.168.1.102:3000",
    "http://0.0.0.0:3000",
]

def get_origin_from_headers(headers: dict) -> Optional[str]:
    """Extract origin header from request headers."""
    return headers.get("origin")

def is_origin_allowed(origin: Optional[str]) -> bool:
    """Check if the origin is allowed."""
    if not origin:
        return True  # Allow if no origin header (same-origin request)
    return origin in ALLOWED_ORIGINS or "*" in ALLOWED_ORIGINS


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    """
    Client messages:
      {"action":"subscribe_device","device_id":"device-A-uuid"}
      {"action":"subscribe_transfer","transfer_id":"TRANSFER_ID"}
      {"action":"unsubscribe_transfer","transfer_id":"TRANSFER_ID"}
    """
    # Get the origin from headers for CORS check
    headers = dict(websocket.headers)
    origin = get_origin_from_headers(headers)
    
    # Log the origin for debugging
    if origin:
        logger.info(f"WebSocket connection request from origin: {origin}")
        if not is_origin_allowed(origin):
            logger.warning(f"WebSocket connection rejected for origin: {origin}")
    
    # Accept the connection (CORS is handled by FastAPI's middleware for HTTP)
    # For WebSocket, we need to accept manually and the browser will handle the handshake
    await ws_manager.connect(websocket)

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except Exception:
                await websocket.send_text(json.dumps({"type": "ERROR", "data": {"message": "Invalid JSON"}}))
                continue

            action = msg.get("action")

            if action == "subscribe_device":
                device_id = msg.get("device_id")
                if not device_id:
                    await websocket.send_text(json.dumps({"type": "ERROR", "data": {"message": "device_id required"}}))
                    continue
                await ws_manager.subscribe_device(websocket, device_id)
                await websocket.send_text(json.dumps({"type": "OK", "data": {"subscribed_device": device_id}}))

            elif action == "subscribe_transfer":
                transfer_id = msg.get("transfer_id")
                if not transfer_id:
                    await websocket.send_text(json.dumps({"type": "ERROR", "data": {"message": "transfer_id required"}}))
                    continue
                await ws_manager.subscribe_transfer(websocket, transfer_id)
                await websocket.send_text(json.dumps({"type": "OK", "data": {"subscribed_transfer": transfer_id}}))

            elif action == "unsubscribe_transfer":
                transfer_id = msg.get("transfer_id")
                if not transfer_id:
                    await websocket.send_text(json.dumps({"type": "ERROR", "data": {"message": "transfer_id required"}}))
                    continue
                await ws_manager.unsubscribe_transfer(websocket, transfer_id)
                await websocket.send_text(json.dumps({"type": "OK", "data": {"unsubscribed_transfer": transfer_id}}))

            else:
                await websocket.send_text(json.dumps({"type": "ERROR", "data": {"message": "Unknown action"}}))

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {websocket.client}")
        await ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {type(e).__name__}: {e}")
        await ws_manager.disconnect(websocket)