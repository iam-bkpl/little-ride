"""WebSocket endpoint for real-time bus location streaming.

Subscribes to the Redis Pub/Sub channel for a specific bus and
forwards every location update to the connected client as JSON.

Includes a heartbeat mechanism to detect stale connections early.
"""

import asyncio
import logging
from collections.abc import AsyncGenerator

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.config.container import ApplicationContainer
from src.domain.ports.location_publisher_port import LocationPublisherPort

logger = logging.getLogger(__name__)

router = APIRouter()

# Seconds between server-side pings when no data is flowing
_HEARTBEAT_INTERVAL = 30


@router.websocket("/ws/bus/{bus_id}")
async def bus_location_stream(websocket: WebSocket, bus_id: str) -> None:
    """Stream live GPS updates for a single bus over WebSocket.

    The client connects to ``/ws/bus/{bus_id}`` and receives JSON frames:

        {"bus_id": "...", "latitude": ..., "longitude": ..., ...}

    A ``{"type": "ping"}`` heartbeat is sent every 30 s of idle time
    so proxies / load-balancers don't kill the connection.
    """
    container: ApplicationContainer = websocket.app.state.container
    publisher: LocationPublisherPort = container.location_publisher()

    await websocket.accept()
    logger.info("WebSocket client connected for bus %s", bus_id)

    subscription: AsyncGenerator[dict, None] = publisher.subscribe(bus_id)  # type: ignore[assignment]

    try:
        await _stream_with_heartbeat(websocket, subscription, bus_id)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected for bus %s", bus_id)
    except Exception:
        logger.exception("WebSocket error for bus %s", bus_id)
    finally:
        # Break out of the async generator so its finally block fires,
        # which unsubscribes from Redis and closes the pubsub connection.
        await subscription.aclose()
        try:
            await websocket.close()
        except Exception:  # noqa: BLE001  # nosec B110
            pass


async def _stream_with_heartbeat(
    websocket: WebSocket,
    subscription: AsyncGenerator[dict, None],
    bus_id: str,
) -> None:
    """Forward location messages to the client, with idle-timeout heartbeats.

    Uses ``anext()`` with a timeout so we can send a ping frame when the
    bus isn't moving and no pub/sub messages arrive.
    """
    while True:
        try:
            location_data = await asyncio.wait_for(
                subscription.__anext__(),
                timeout=_HEARTBEAT_INTERVAL,
            )
            await websocket.send_json(location_data)
        except TimeoutError:
            # No data within the heartbeat window — send a keep-alive
            await websocket.send_json({"type": "ping"})
            logger.debug("Heartbeat sent for bus %s", bus_id)
        except StopAsyncIteration:
            # Redis subscription ended (shouldn't happen normally)
            logger.warning("Redis subscription ended for bus %s", bus_id)
            break
