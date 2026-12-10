"""Entry point: load the fleet config, spawn one asyncio task per drone, publish to MQTT."""

import asyncio
import logging
import random

from drone_simulator.drone import Drone
from drone_simulator.fleet_config import DroneConfig, load_fleet_config
from drone_simulator.movement import movement_for_mode
from drone_simulator.mqtt_telemetry_publisher import MqttTelemetryPublisher
from drone_simulator.settings import load_settings
from drone_simulator.telemetry import telemetry_from_drone
from drone_simulator.telemetry_publisher import TelemetryPublisher

TICK_S = 1.0

log = logging.getLogger("drone_simulator")


def build_drone(config: DroneConfig, rng: random.Random) -> Drone:
    # Config (outside layer) is converted into core types here, so movement.py never sees config.
    route = [point.to_position() for point in config.route] if config.route else None
    box = config.box.to_box() if config.box else None
    movement = movement_for_mode(config.mode, route=route, box=box, rng=rng)
    return Drone(
        drone_id=config.id,
        position=config.home.to_position(),
        movement=movement,
        mode=config.mode,
        speed_mps=config.speed_mps,
        altitude_m=config.altitude_m,
    )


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
    fleet = load_fleet_config(settings.fleet_config_path)
    # Deterministic-ish seed per drone id, so random-mode drones replay the same path on rerun.
    drones = [build_drone(dc, random.Random(dc.id)) for dc in fleet.drones]
    publisher = MqttTelemetryPublisher(
        settings.mqtt_host, settings.mqtt_port, client_id="drone-simulator"
    )
    log.info("Flying %d drones: %s", len(drones), ", ".join(d.drone_id for d in drones))
    # TaskGroup: if one task crashes, the others are cancelled and the error surfaces.
    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(publisher.keep_connected())
        for drone in drones:
            tasks.create_task(fly_and_publish(drone, publisher))


def run() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        asyncio.run(run_simulator())
    except KeyboardInterrupt:
        log.info("Stopped")
