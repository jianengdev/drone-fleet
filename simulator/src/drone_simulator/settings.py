"""Settings from environment variables (documented in .env.example)."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    mqtt_host: str
    mqtt_port: int
    fleet_config_path: Path


def load_settings() -> Settings:
    return Settings(
        mqtt_host=os.environ.get("MQTT_HOST", "localhost"),
        mqtt_port=int(os.environ.get("MQTT_PORT", "1883")),
        fleet_config_path=Path(os.environ.get("FLEET_CONFIG", "fleet.toml")),
    )
