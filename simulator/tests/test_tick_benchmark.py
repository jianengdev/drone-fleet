"""Tick-time benchmark (experiment for step 3, not a correctness test).

Measures how long `drone.advance()` + `telemetry_from_drone()` take per drone,
at 5/100/1000 drones. MQTT is excluded on purpose: we want the CPU baseline,
not broker/network variance.

Gated on RUN_TICK_BENCHMARK=1 so `uv run pytest` stays fast in dev and CI.
"""

import os
import random
import statistics
import time

import pytest

from drone_simulator.drone import Drone
from drone_simulator.movement import (
    PatrolMovement,
    RandomMovement,
    WaypointsMovement,
)
from drone_simulator.navigation import Box, Position
from drone_simulator.telemetry import telemetry_from_drone

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_TICK_BENCHMARK") != "1",
    reason="set RUN_TICK_BENCHMARK=1 to run",
)

TICK_S = 1.0
TICKS = 100  # ticks per measurement; enough to smooth jitter without dragging the test
A = Position(lat=39.4555, lon=-0.3510)
B = Position(lat=39.4615, lon=-0.3245)
C = Position(lat=39.4766, lon=-0.3752)
BOX = Box(min_lat=39.46, max_lat=39.48, min_lon=-0.39, max_lon=-0.36)


def _make_drones(n: int) -> list[Drone]:
    """Mix of modes, round-robin, so the benchmark exercises all three strategies."""
    drones: list[Drone] = []
    for i in range(n):
        drone_id = f"drone-{i:03d}"
        mode_i = i % 3
        if mode_i == 0:
            movement = WaypointsMovement(route=[A, B, C])
            start = A
        elif mode_i == 1:
            movement = PatrolMovement(route=[A, B, C])
            start = A
        else:
            movement = RandomMovement(box=BOX, rng=random.Random(i))
            start = Position(lat=39.47, lon=-0.375)
        drones.append(Drone(drone_id=drone_id, position=start, movement=movement))
    return drones


def _one_tick(drones: list[Drone]) -> float:
    start = time.perf_counter()
    for seq, drone in enumerate(drones):
        drone.advance(TICK_S)
        telemetry_from_drone(drone, seq)
    return time.perf_counter() - start


@pytest.mark.parametrize("fleet_size", [5, 100, 1000])
def test_report_tick_time(fleet_size: int, capsys: pytest.CaptureFixture[str]) -> None:
    drones = _make_drones(fleet_size)
    # One warm-up loop to touch caches, then measure.
    _one_tick(drones)
    samples = [_one_tick(drones) for _ in range(TICKS)]
    median_ms = statistics.median(samples) * 1000
    p95_ms = statistics.quantiles(samples, n=20)[-1] * 1000
    per_drone_us = (median_ms * 1000) / fleet_size
    with capsys.disabled():
        print(
            f"\n{fleet_size:>5} drones  median={median_ms:6.2f} ms  "
            f"p95={p95_ms:6.2f} ms  per-drone≈{per_drone_us:6.1f} µs"
        )
