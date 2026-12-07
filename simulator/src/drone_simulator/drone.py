"""One simulated drone: where it is and how it moves. Knows nothing about MQTT."""

from dataclasses import dataclass, field

from drone_simulator.navigation import Position, heading_deg, move_towards


@dataclass
class Drone:
    drone_id: str
    waypoints: list[Position]
    speed_mps: float = 15.0
    altitude_m: float = 120.0
    battery_pct: float = 100.0  # constant for now; drains from step 4
    mode: str = "waypoints"
    state: str = "flying"
    position: Position = field(init=False)
    heading_deg: float = field(init=False, default=0.0)
    _next_waypoint_index: int = field(init=False, default=1)

    def __post_init__(self) -> None:
        if len(self.waypoints) < 2:
            raise ValueError("A waypoints drone needs at least 2 waypoints")
        self.position = self.waypoints[0]

    @property
    def next_waypoint(self) -> Position:
        return self.waypoints[self._next_waypoint_index]

    def advance(self, elapsed_s: float) -> None:
        """Fly for elapsed_s seconds towards the next waypoint, looping back to the first."""
        target = self.next_waypoint
        self.heading_deg = heading_deg(self.position, target)
        self.position = move_towards(self.position, target, self.speed_mps * elapsed_s)
        if self.position == target:
            self._next_waypoint_index = (self._next_waypoint_index + 1) % len(self.waypoints)
