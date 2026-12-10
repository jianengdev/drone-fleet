"""Movement strategies: one per mode, behind a common Protocol.

The drone delegates every tick to its Movement, so adding a mode is adding a
class (open/closed), and each mode owns its state — Drone stays about
identity and current position only.
"""

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol

from drone_simulator.navigation import Box, Position, heading_deg, move_towards

if TYPE_CHECKING:
    # Type hints only: drone.py imports this module, so a runtime import would be circular.
    from drone_simulator.drone import Drone, Mode


class Movement(Protocol):
    def step(self, drone: "Drone", elapsed_s: float) -> None:
        """Update drone.position and drone.heading_deg for one tick."""
        ...


@dataclass
class WaypointsMovement:
    """Fly to each waypoint in order, then loop back to the first."""

    route: list[Position]
    _next_index: int = field(default=1, init=False)

    def step(self, drone: "Drone", elapsed_s: float) -> None:
        target = self.route[self._next_index]
        drone.heading_deg = heading_deg(drone.position, target)
        drone.position = move_towards(drone.position, target, drone.speed_mps * elapsed_s)
        if drone.position == target:
            self._next_index = (self._next_index + 1) % len(self.route)


@dataclass
class PatrolMovement:
    """Ping-pong along the route: forward to the last point, then back to the first.

    Different from waypoints (which flies straight from the last point back to the
    first): a patrol retraces its path, which is how a real guard would walk a perimeter.
    """

    route: list[Position]
    _next_index: int = field(default=1, init=False)
    _direction: int = field(default=1, init=False)  # +1 forward, -1 backward

    def step(self, drone: "Drone", elapsed_s: float) -> None:
        target = self.route[self._next_index]
        drone.heading_deg = heading_deg(drone.position, target)
        drone.position = move_towards(drone.position, target, drone.speed_mps * elapsed_s)
        if drone.position == target:
            # At an endpoint, flip direction so we walk back.
            if self._next_index == len(self.route) - 1:
                self._direction = -1
            elif self._next_index == 0:
                self._direction = 1
            self._next_index += self._direction


@dataclass
class RandomMovement:
    """Wander: pick a random point inside the box, fly there, pick another.

    rng is injected so tests can seed it and get deterministic traces.
    """

    box: Box
    rng: random.Random
    _target: Position | None = field(default=None, init=False)

    def _pick_target(self) -> Position:
        return Position(
            lat=self.rng.uniform(self.box.min_lat, self.box.max_lat),
            lon=self.rng.uniform(self.box.min_lon, self.box.max_lon),
        )

    def step(self, drone: "Drone", elapsed_s: float) -> None:
        if self._target is None or drone.position == self._target:
            self._target = self._pick_target()
        drone.heading_deg = heading_deg(drone.position, self._target)
        drone.position = move_towards(drone.position, self._target, drone.speed_mps * elapsed_s)


def movement_for_mode(
    mode: "Mode",
    *,
    route: list[Position] | None,
    box: Box | None,
    rng: random.Random,
) -> Movement:
    """Factory: pick the strategy class for a mode.

    Real errors, not asserts: Python can run with asserts switched off (-O),
    and a missing route should always fail loudly.
    """
    if mode in ("waypoints", "patrol"):
        if route is None:
            raise ValueError(f"mode={mode} needs a route")
        return (
            WaypointsMovement(route=route) if mode == "waypoints" else PatrolMovement(route=route)
        )
    if mode == "random":
        if box is None:
            raise ValueError("mode=random needs a box")
        return RandomMovement(box=box, rng=rng)
    raise ValueError(f"unknown mode: {mode}")
