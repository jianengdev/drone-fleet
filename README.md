# Drone Fleet Control Center

A control center for a fleet of simulated drones flying over Valencia, built step by step with an AI-agent workflow.

> **Status:** Tier 1 in progress, step 2 (one drone publishing telemetry).

## What it will do (Tier 1)

```
Python simulator ──MQTT──▶ Mosquitto ──▶ Node gateway ──WebSocket──▶ React + MapLibre map
```

Five drones publish their position, battery and mode every second. A gateway forwards them to the browser, and a map of Valencia shows them moving live.

## Where things are

| Path | What |
|---|---|
| `AGENTS.md` | Instructions for AI coding agents (the source of truth; `CLAUDE.md` points here) |
| `docs/tier-1-spec.md` | What we're building now, the decisions and the step list |
| `docs/messaging.md` | Every message topic and payload |
| `docs/interview-notes.md` | What each step teaches |
| `.claude/settings.json` | Agent permissions (e.g. never read `.env`) |
| `.env.example` | Settings to copy into your own `.env` |
| `.pre-commit-config.yaml` | Git hooks: secret scanning before every commit |
| `.github/workflows/` | CI: secret scan on every push |
| `simulator/` | Python drones (see its README) |
| `contracts/` | Message contracts as JSON Schema, shared by every service |
| `docker-compose.yml` | Starts the services (now: the MQTT broker) |
| `infra/mosquitto/` | Broker config |

## Run it

Requires Docker. One-time setup after cloning:

```bash
uv tool install pre-commit   # git hook manager
pre-commit install           # activates the secret-scanning hook for this clone
```


```bash
docker compose up -d                      # start the MQTT broker
docker compose exec mosquitto mosquitto_sub -t 'fleet/#' -v      # terminal 1: listen to everything under fleet/
docker compose exec mosquitto mosquitto_pub -t fleet/test -m hi  # terminal 2: publish a test message
docker compose down                       # stop
```

Then start a drone: `cd simulator && uv run drone-simulator` (details in `simulator/README.md`).
