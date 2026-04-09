from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pitwall.replay.engine import stream_race_replay
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.websocket("/ws")
async def websocket_replay_endpoint(websocket: WebSocket, session_id: str = "2024_Monza", speed_multiplier: float = 1.0):
    """
    Initiates a continuous full-race replay loop structurally broadcasting
    lap telemetry and ML updates dynamically over TCP WebSockets.
    """
    await websocket.accept()
    logger.info(f"WebSocket Client connected for session playback: {session_id}")
    
    try:
        # Loop over the generator streaming simulated time-series race laps
        async for payload in stream_race_replay(session_id, speed_multiplier):
            await websocket.send_json(payload)
            
    except WebSocketDisconnect:
        logger.info(f"WebSocket Client explicitly disconnected from: {session_id}")
    except Exception as e:
        logger.error(f"Streaming Error on WS Route: {e}")
