"""Entry point: one drone flying waypoints over Valencia, publishing once a second."""

import asyncio
import logging

from drone_simulator.drone import Drone
from drone_simulator.mqtt_telemetry_publisher import MqttTelemetryPublisher
from drone_simulator.navigation import Position
from drone_simulator.settings import load_settings
from drone_simulator.telemetry import telemetry_from_drone
from drone_simulator.telemetry_publisher import TelemetryPublisher

TICK_S = 1.0

# City of Arts and Sciences → port → old town, then back to the start.
VALENCIA_TOUR = [
    Position(lat=39.4555, lon=-0.3510),  # City of Arts and Sciences
    Position(lat=39.4615, lon=-0.3245),  # Marina (port)
    Position(lat=39.4766, lon=-0.3752),  # Plaza de la Virgen (old town)
]

log = logging.getLogger("drone_simulator")


async def fly_and_publish(drone: Drone, publisher: TelemetryPublisher) -> None:
    """One drone's life: move, report, wait. seq keeps counting even when a message is dropped."""
    seq = 0
    while True:
        drone.advance(TICK_S)
        sent = await publisher.publish(telemetry_from_drone(drone, seq))
        if not sent:
            log.debug("%s: dropped seq %d (not connected)", drone.drone_id, seq)
        seq += 1
        await asyncio.sleep(TICK_S)


async def run_simulator() -> None:
    settings = load_settings()
    publisher = MqttTelemetryPublisher(
        settings.mqtt_host, settings.mqtt_port, client_id="drone-simulator"
    )
    drone = Drone(drone_id="drone-01", waypoints=VALENCIA_TOUR)
    # TaskGroup: if one task crashes, the others are cancelled and the error surfaces (no silent failures).
    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(publisher.keep_connected())
        tasks.create_task(fly_and_publish(drone, publisher))


def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        asyncio.run(run_simulator())
    except KeyboardInterrupt:
        log.info("Stopped")
