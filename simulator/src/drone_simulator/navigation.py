"""Flat-earth navigation maths for short distances.

Over a city (a few km), treating the Earth as flat around the drone is accurate
to well under 1 m, and much simpler to read than great-circle formulas.
"""

import math
from dataclasses import dataclass

EARTH_RADIUS_M = 6_371_000


@dataclass(frozen=True)
class Position:
    lat: float  # degrees
    lon: float  # degrees


@dataclass(frozen=True)
class Box:
    """An area on the map, aligned to north/south and east/west. Degrees."""

    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float


def _offset_m(start: Position, end: Position) -> tuple[float, float]:
    """East and north distance in metres from start to end."""
    lat_rad = math.radians(start.lat)
    east_m = math.radians(end.lon - start.lon) * math.cos(lat_rad) * EARTH_RADIUS_M
    north_m = math.radians(end.lat - start.lat) * EARTH_RADIUS_M
    return east_m, north_m


def distance_m(start: Position, end: Position) -> float:
    east_m, north_m = _offset_m(start, end)
    return math.hypot(east_m, north_m)


def heading_deg(start: Position, end: Position) -> float:
    """Compass heading from start to end: 0 = north, 90 = east."""
    east_m, north_m = _offset_m(start, end)
    return math.degrees(math.atan2(east_m, north_m)) % 360


def move_towards(start: Position, target: Position, step_m: float) -> Position:
    """Move up to step_m metres towards target, stopping exactly on it."""
    remaining_m = distance_m(start, target)
    if remaining_m <= step_m:
        return target
    fraction = step_m / remaining_m
    return Position(
        lat=start.lat + (target.lat - start.lat) * fraction,
        lon=start.lon + (target.lon - start.lon) * fraction,
    )
