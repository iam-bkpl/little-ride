"""Taskiq task: process a bus location update (ETA calculation + notification dispatch).

Arguments are primitives (serializable over Redis).  The task builds the
required services from the DI container at execution time.
"""

import logging

from src.application.dto.location import BusLocationUpdate
from src.domain.exceptions.core import DomainException
from src.infrastructure.workers.broker import broker

logger = logging.getLogger(__name__)


@broker.task
async def process_bus_location(
    bus_id: str,
    latitude: float,
    longitude: float,
    speed: float | None = None,
    heading: float | None = None,
) -> None:
    """Calculate ETAs for a bus and dispatch notifications if thresholds are met.

    This is the glue between the MQTT GPS pipeline and the application-layer
    ETA + notification services.  It runs as an async background task on a
    taskiq worker process.
    """
    from src.config.container import bootstrap_container

    container = bootstrap_container()

    try:
        update = BusLocationUpdate(
            bus_id=bus_id,
            latitude=latitude,
            longitude=longitude,
            speed=speed,
            heading=heading,
        )

        eta_result = await container.eta_service().calculate_etas(update)

        if eta_result is None:
            logger.debug(
                "No active trip for bus %s — skipping notification check", bus_id
            )
            return

        results = await container.notification_dispatch_service().process_eta_result(
            eta_result
        )

        sent = sum(1 for r in results if r.sent)
        skipped = sum(1 for r in results if r.skipped_duplicate)

        if sent or skipped:
            logger.info(
                "Bus %s — sent %d notifications, skipped %d duplicates",
                bus_id,
                sent,
                skipped,
            )

    except DomainException:
        logger.exception("Domain error processing location for bus %s", bus_id)
    except Exception:
        logger.exception("Unexpected error processing location for bus %s", bus_id)
