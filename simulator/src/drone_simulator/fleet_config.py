"""Fleet configuration loaded from TOML.

The simulator reads which drones to spawn from a config file, so the fleet shape
is data (editable without touching Python). TOML is in the stdlib via tomllib
and supports comments, which matters for a file a human is expected to edit.
"""

import tomllib
from pathlib import Path
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from drone_simulator.drone import Mode  # single source of truth for the mode list
from drone_simulator.navigation import Box, Position


class _ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ConfigPosition(_ConfigModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)

    def to_position(self) -> Position:
        return Position(lat=self.lat, lon=self.lon)


class ConfigBox(_ConfigModel):
    """Axis-aligned bounding box in degrees. Used by random-mode drones."""

    min_lat: float = Field(ge=-90, le=90)
    max_lat: float = Field(ge=-90, le=90)
    min_lon: float = Field(ge=-180, le=180)
    max_lon: float = Field(ge=-180, le=180)

    @model_validator(mode="after")
    def _ranges_ordered(self) -> Self:
        if self.min_lat >= self.max_lat or self.min_lon >= self.max_lon:
            raise ValueError("box min_* must be strictly less than max_*")
        return self

    def to_box(self) -> Box:
        return Box(
            min_lat=self.min_lat, max_lat=self.max_lat, min_lon=self.min_lon, max_lon=self.max_lon
        )


class DroneConfig(_ConfigModel):
    id: str = Field(pattern=r"^drone-\d{2,}$")
    mode: Mode
    home: ConfigPosition
    # Mode-specific fields: a route for waypoints/patrol, a box for random.
    # Kept optional on the model; the validator below enforces the right one is present.
    route: list[ConfigPosition] | None = None
    box: ConfigBox | None = None
    speed_mps: float = Field(default=15.0, gt=0)
    altitude_m: float = Field(default=120.0, ge=0)

    @model_validator(mode="after")
    def _mode_fields_present(self) -> Self:
        if self.mode in ("waypoints", "patrol"):
            if self.route is None or len(self.route) < 2:
                raise ValueError(
                    f"{self.id}: mode={self.mode} needs a route with at least 2 points"
                )
            if self.box is not None:
                raise ValueError(f"{self.id}: mode={self.mode} must not set box")
        elif self.mode == "random":
            if self.box is None:
                raise ValueError(f"{self.id}: mode=random needs a box")
            if self.route is not None:
                raise ValueError(f"{self.id}: mode=random must not set route")
        return self


class FleetConfig(_ConfigModel):
    drones: list[DroneConfig] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique_ids(self) -> Self:
        ids = [d.id for d in self.drones]
        if len(set(ids)) != len(ids):
            raise ValueError("drone ids must be unique")
        return self


def load_fleet_config(path: Path) -> FleetConfig:
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    return FleetConfig.model_validate(raw)
