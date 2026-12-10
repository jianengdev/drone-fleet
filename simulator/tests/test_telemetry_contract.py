"""Contract test: what Python sends must match the shared JSON Schema.

If someone changes the Pydantic model or the schema and they drift apart, this fails.
"""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, ValidationError

from drone_simulator.drone import Drone
from drone_simulator.movement import WaypointsMovement
from drone_simulator.navigation import Position
from drone_simulator.telemetry import telemetry_from_drone, telemetry_topic

SCHEMA_PATH = Path(__file__).parents[2] / "contracts" / "telemetry.v1.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text())
VALIDATOR = Draft202012Validator(SCHEMA, format_checker=Draft202012Validator.FORMAT_CHECKER)


def _sample_message() -> dict:
    start = Position(39.4555, -0.3510)
    drone = Drone(
        drone_id="drone-01",
        position=start,
        movement=WaypointsMovement(route=[start, Position(39.4615, -0.3245)]),
    )
    drone.advance(1)
    return json.loads(telemetry_from_drone(drone, seq=7).to_json())


def test_published_telemetry_matches_the_shared_schema() -> None:
    VALIDATOR.validate(_sample_message())


def test_wire_format_uses_camel_case() -> None:
    message = _sample_message()
    assert "droneId" in message and "drone_id" not in message


def test_schema_rejects_a_message_with_a_missing_field() -> None:
    message = _sample_message()
    del message["seq"]
    with pytest.raises(ValidationError):
        VALIDATOR.validate(message)


def test_topic_follows_the_documented_pattern() -> None:
    assert telemetry_topic("drone-01") == "fleet/drones/drone-01/telemetry"
