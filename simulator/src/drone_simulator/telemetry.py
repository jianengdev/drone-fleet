"""The telemetry message (contract v1, see contracts/telemetry.v1.schema.json).

Python field names are snake_case; on the wire they become camelCase,
because the contract is shared with TypeScript (and later Go).
"""

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from drone_simulator.drone import Drone

SCHEMA_VERSION = 1


class _ContractModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, frozen=True)


class TelemetryPosition(_ContractModel):
    lat: float
    lon: float


class Telemetry(_ContractModel):
    schema_version: Literal[1] = SCHEMA_VERSION
    drone_id: str
    seq: int
    ts: str
    position: TelemetryPosition
    altitude_m: float
    heading_deg: float
    speed_mps: float
    battery_pct: float
    mode: Literal["patrol", "waypoints", "random"]
    state: Literal["flying", "returning", "charging"]

    def to_json(self) -> str:
        return self.model_dump_json(by_alias=True)


def utc_timestamp() -> str:
    """ISO 8601 UTC with milliseconds, e.g. 2026-12-07T21:46:00.123Z."""
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def telemetry_from_drone(drone: Drone, seq: int) -> Telemetry:
    return Telemetry(
        drone_id=drone.drone_id,
        seq=seq,
        ts=utc_timestamp(),
        position=TelemetryPosition(lat=drone.position.lat, lon=drone.position.lon),
        altitude_m=drone.altitude_m,
        heading_deg=round(drone.heading_deg, 1),
        speed_mps=drone.speed_mps,
        battery_pct=drone.battery_pct,
        mode=drone.mode,
        state=drone.state,
    )


def telemetry_topic(drone_id: str) -> str:
    return f"fleet/drones/{drone_id}/telemetry"
