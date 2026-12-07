import pytest

from drone_simulator.drone import Drone
from drone_simulator.navigation import Position, distance_m, heading_deg, move_towards

CITY_OF_ARTS = Position(lat=39.4555, lon=-0.3510)
PORT = Position(lat=39.4615, lon=-0.3245)


def test_heading_due_north_is_zero_and_due_east_is_ninety() -> None:
    start = Position(lat=39.0, lon=-0.3)
    assert heading_deg(start, Position(lat=39.1, lon=-0.3)) == pytest.approx(0)
    assert heading_deg(start, Position(lat=39.0, lon=-0.2)) == pytest.approx(90)


def test_distance_city_of_arts_to_port_is_about_2_4_km() -> None:
    assert distance_m(CITY_OF_ARTS, PORT) == pytest.approx(2_390, rel=0.02)


def test_move_towards_advances_exactly_one_step() -> None:
    after = move_towards(CITY_OF_ARTS, PORT, step_m=100)
    assert distance_m(CITY_OF_ARTS, after) == pytest.approx(100, rel=0.001)


def test_move_towards_stops_on_target_instead_of_overshooting() -> None:
    assert move_towards(CITY_OF_ARTS, PORT, step_m=1_000_000) == PORT


def test_drone_loops_back_to_first_waypoint() -> None:
    drone = Drone(drone_id="drone-01", waypoints=[CITY_OF_ARTS, PORT], speed_mps=1_000_000)
    drone.advance(1)  # reaches PORT
    drone.advance(1)  # back to the start
    assert drone.position == CITY_OF_ARTS
