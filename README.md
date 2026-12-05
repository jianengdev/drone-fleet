# Drone Fleet Control Center

A control center for a fleet of simulated drones flying over Valencia, built step by step with an AI-agent workflow.

> **Status:** Tier 1 in progress, step 0 (skeleton). Nothing runs yet.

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

## Run it

Coming in step 1.
