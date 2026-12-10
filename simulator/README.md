# simulator

Simulated drones that fly over Valencia and publish their telemetry over MQTT.

**Now (step 3):** a fleet of 5 drones, described in `fleet.toml`, in all three modes (`waypoints`, `patrol`, `random`). Each drone publishes once a second.

## Publishes

| Topic | Payload | QoS |
|---|---|---|
| `fleet/drones/{droneId}/telemetry` | `contracts/telemetry.v1.schema.json` (see `docs/messaging.md`) | 0 |

Subscribes to nothing yet (commands arrive in Tier 2).

## Run

Needs the broker running (`docker compose up -d` in the repo root).

```bash
cd simulator
uv run drone-simulator                           # start the fleet (uses ./fleet.toml)
FLEET_CONFIG=/path/to/other.toml uv run drone-simulator  # swap in a different fleet
PYTHONASYNCIODEBUG=1 uv run drone-simulator      # same, with asyncio debug mode: warns if anything blocks the loop
uv run pytest                                    # tests (navigation, movement, config, contract)
RUN_TICK_BENCHMARK=1 uv run pytest -s tests/test_tick_benchmark.py  # tick-time benchmark at 5/100/1000 drones
uv run ruff format .                             # format (agents get this automatically via a hook)
```

Settings (environment variables, defaults in brackets): `MQTT_HOST` [localhost], `MQTT_PORT` [1883], `FLEET_CONFIG` [`fleet.toml`].

## The fleet file

`fleet.toml` is a list of `[[drones]]` tables — one per drone. Modes:

| Mode | Extra fields | Behaviour |
|---|---|---|
| `waypoints` | `route` (≥2 points) | Fly the list in order, then fly straight back to the first point and loop. |
| `patrol` | `route` (≥2 points) | Ping-pong: forward to the last point, then back to the first. |
| `random` | `box` (lat/lon min+max) | Pick a random target inside the box, fly there, pick another. |

Shared fields: `id` (must match `drone-NN`), `home` (start position), optional `speed_mps`, optional `altitude_m`.

## Code map

| File | Job |
|---|---|
| `fleet.toml` | Which drones to spawn and how they fly |
| `src/drone_simulator/main.py` | Entry point: loads the fleet config, spawns one asyncio task per drone |
| `src/drone_simulator/fleet_config.py` | TOML loader + Pydantic validation |
| `src/drone_simulator/drone.py` | One drone's identity and current position; delegates movement |
| `src/drone_simulator/movement.py` | The three movement strategies behind one `Movement` protocol (core: never imports config) |
| `src/drone_simulator/navigation.py` | Distance, heading and movement maths |
| `src/drone_simulator/telemetry.py` | The telemetry message (Pydantic) and its topic |
| `src/drone_simulator/telemetry_publisher.py` | The port: what any transport must offer |
| `src/drone_simulator/mqtt_telemetry_publisher.py` | The MQTT adapter (aiomqtt), including reconnects |
| `src/drone_simulator/settings.py` | Settings from environment variables |
| `tests/` | Tests: navigation, movement, config, contract, and the optional benchmark |
