"""Tests for the TOML fleet config loader and its validation rules."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from drone_simulator.fleet_config import load_fleet_config

REPO_FLEET = Path(__file__).parents[1] / "fleet.toml"


def _write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "fleet.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_loads_the_repo_fleet() -> None:
    fleet = load_fleet_config(REPO_FLEET)
    ids = [d.id for d in fleet.drones]
    assert len(ids) == 5
    assert set(ids) == {"drone-01", "drone-02", "drone-03", "drone-04", "drone-05"}


def test_waypoints_drone_without_route_is_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        """
        [[drones]]
        id = "drone-01"
        mode = "waypoints"
        home = { lat = 39.46, lon = -0.37 }
        """,
    )
    with pytest.raises(ValidationError, match="needs a route"):
        load_fleet_config(path)


def test_random_drone_without_box_is_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        """
        [[drones]]
        id = "drone-01"
        mode = "random"
        home = { lat = 39.46, lon = -0.37 }
        """,
    )
    with pytest.raises(ValidationError, match="needs a box"):
        load_fleet_config(path)


def test_duplicate_ids_are_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        """
        [[drones]]
        id = "drone-01"
        mode = "waypoints"
        home = { lat = 39.46, lon = -0.37 }
        route = [{ lat = 39.46, lon = -0.37 }, { lat = 39.47, lon = -0.38 }]

        [[drones]]
        id = "drone-01"
        mode = "waypoints"
        home = { lat = 39.46, lon = -0.37 }
        route = [{ lat = 39.46, lon = -0.37 }, { lat = 39.47, lon = -0.38 }]
        """,
    )
    with pytest.raises(ValidationError, match="unique"):
        load_fleet_config(path)


def test_unknown_mode_is_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        """
        [[drones]]
        id = "drone-01"
        mode = "teleport"
        home = { lat = 39.46, lon = -0.37 }
        """,
    )
    with pytest.raises(ValidationError):
        load_fleet_config(path)


def test_unknown_field_is_rejected(tmp_path: Path) -> None:
    """extra='forbid' catches typos in the config (e.g. `routes` vs `route`)."""
    path = _write(
        tmp_path,
        """
        [[drones]]
        id = "drone-01"
        mode = "waypoints"
        home = { lat = 39.46, lon = -0.37 }
        routes = [{ lat = 39.46, lon = -0.37 }, { lat = 39.47, lon = -0.38 }]
        """,
    )
    with pytest.raises(ValidationError):
        load_fleet_config(path)
