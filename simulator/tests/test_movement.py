"""Tests for the movement strategies (waypoints, patrol, random)."""

import random

from drone_simulator.drone import Drone
from drone_simulator.movement import PatrolMovement, RandomMovement, WaypointsMovement
from drone_simulator.navigation import Box, Position

A = Position(lat=39.4555, lon=-0.3510)
B = Position(lat=39.4615, lon=-0.3245)
C = Position(lat=39.4766, lon=-0.3752)


def _drone(start: Position, movement) -> Drone:
    # Huge speed so each tick covers the full leg: we care about which point we reach next,
    # not the fractional step in between.
    return Drone(drone_id="drone-01", position=start, movement=movement, speed_mps=1_000_000)


def test_waypoints_loops_back_to_the_first_point() -> None:
    drone = _drone(A, WaypointsMovement(route=[A, B]))
    drone.advance(1)  # reaches B
    drone.advance(1)  # flies back to A (one huge step), then the loop starts again
    assert drone.position == A


def test_patrol_ping_pongs_instead_of_looping() -> None:
    """Three-point route: forward A→B→C, then back C→B→A."""
    drone = _drone(A, PatrolMovement(route=[A, B, C]))
    drone.advance(1)  # A → B
    assert drone.position == B
    drone.advance(1)  # B → C
    assert drone.position == C
    drone.advance(1)  # C → B (direction flipped)
    assert drone.position == B
    drone.advance(1)  # B → A
    assert drone.position == A
    drone.advance(1)  # A → B (direction flipped back)
    assert drone.position == B


def test_random_stays_inside_the_box_across_many_ticks() -> None:
    box = Box(min_lat=39.46, max_lat=39.48, min_lon=-0.39, max_lon=-0.36)
    movement = RandomMovement(box=box, rng=random.Random(42))
    drone = _drone(Position(lat=39.47, lon=-0.375), movement)
    # Advance normal-speed so the drone has to pick several targets over time.
    for _ in range(500):
        drone.advance(1.0)
        assert box.min_lat <= drone.position.lat <= box.max_lat
        assert box.min_lon <= drone.position.lon <= box.max_lon


def test_random_is_deterministic_for_a_seeded_rng() -> None:
    box = Box(min_lat=39.46, max_lat=39.48, min_lon=-0.39, max_lon=-0.36)

    def trace(seed: int) -> list[Position]:
        drone = _drone(
            Position(lat=39.47, lon=-0.375),
            RandomMovement(box=box, rng=random.Random(seed)),
        )
        out = []
        for _ in range(10):
            drone.advance(1.0)
            out.append(drone.position)
        return out

    assert trace(1) == trace(1)
    assert trace(1) != trace(2)
