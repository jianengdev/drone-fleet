"""One simulated drone: where it is and how fast. Knows nothing about MQTT or routes.

Movement is injected (strategy pattern), so a new mode = a new Movement class,
not a change to Drone.
"""

from dataclasses import dataclass, field
from typing import Literal

from drone_simulator.movement import Movement
from drone_simulator.navigation import Position

Mode = Literal["patrol", "waypoints", "random"]
State = Literal["flying", "returning", "charging"]


@dataclass
class Drone:
    drone_id: str
    position: Position
    movement: Movement
    mode: Mode = "waypoints"
    speed_mps: float = 15.0
    altitude_m: float = 120.0
    battery_pct: float = 100.0  # constant for now; drains from step 4
    state: State = "flying"
    heading_deg: float = field(default=0.0)

    def advance(self, elapsed_s: float) -> None:
        """Delegate one tick of movement to the current strategy."""
        self.movement.step(self, elapsed_s)
