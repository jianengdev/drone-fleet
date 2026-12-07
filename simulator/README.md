# simulator

Simulated drones that fly over Valencia and publish their telemetry over MQTT.

**Now (step 2):** one drone (`drone-01`) flies City of Arts and Sciences → port → old town and back, once a second.

## Publishes

| Topic | Payload | QoS |
|---|---|---|
| `fleet/drones/{droneId}/telemetry` | `contracts/telemetry.v1.schema.json` (see `docs/messaging.md`) | 0 |

Subscribes to nothing yet (commands arrive in Tier 2).

## Run

Needs the broker running (`docker compose up -d` in the repo root).

```bash
cd simulator
uv run drone-simulator                           # start flying
PYTHONASYNCIODEBUG=1 uv run drone-simulator      # same, with asyncio debug mode: warns if anything blocks the loop
uv run pytest                                    # tests (navigation + contract)
uv run ruff format .                             # format (agents get this automatically via a hook)
```

Settings (environment variables, defaults in brackets): `MQTT_HOST` [localhost], `MQTT_PORT` [1883].

## Code map

| File | Job |
|---|---|
| `src/drone_simulator/main.py` | Entry point: creates the drone and the publisher, runs them as asyncio tasks |
| `src/drone_simulator/drone.py` | One drone's state and movement (no MQTT here) |
| `src/drone_simulator/navigation.py` | Distance, heading and movement maths |
| `src/drone_simulator/telemetry.py` | The telemetry message (Pydantic) and its topic |
| `src/drone_simulator/telemetry_publisher.py` | The port: what any transport must offer |
| `src/drone_simulator/mqtt_telemetry_publisher.py` | The MQTT adapter (aiomqtt), including reconnects |
| `src/drone_simulator/settings.py` | Settings from environment variables |
| `tests/` | Navigation tests and the contract test |
