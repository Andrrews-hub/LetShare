import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.realtime.ws_manager import ws_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    """
    Client messages:
      {"action":"subscribe_device","device_id":"device-A-uuid"}
      {"action":"subscribe_transfer","transfer_id":"TRANSFER_ID"}
      {"action":"unsubscribe_transfer","transfer_id":"TRANSFER_ID"}
    """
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