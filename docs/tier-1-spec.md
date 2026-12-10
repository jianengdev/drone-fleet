# Tier 1 spec: Drone Fleet Control Center

**Status:** agreed with Jianeng · 5 Dec 2026 (the tier order is still open, see §10)

## 1. Goal

Show 5 simulated drones moving live over Valencia in a browser, built with a professional AI-agent workflow you can show in an interview.

**Done when:** from a clean clone, `docker compose up` starts everything and the map shows the 5 drones moving.

## 2. Not in Tier 1

- Sending commands to drones (Tier 2)
- NATS, Postgres/PostGIS, geofences, offline detection (Tier 2)
- MCP server and AI agent (Tier 3)
- 3D drones with Three.js (optional, after Tier 1)
- Login and roles (Tier 4)

## 3. Architecture

```
simulator (Python, aiomqtt)
   │  MQTT · fleet/drones/{droneId}/telemetry · QoS 0
   ▼
Mosquitto (MQTT broker)
   │  gateway subscribes to fleet/drones/+/telemetry
   ▼
gateway (Node + TypeScript)
   │  WebSocket · { type: "telemetry", data }
   ▼
web (React + MapLibre + OpenFreeMap tiles)
```

## 4. Design principles

The full list is in `AGENTS.md`. In short: clarity first · services only talk through messages · one contract (JSON Schema) · transport behind an interface (ports and adapters) · measurable from day one (`ts` + `seq`) · config from environment variables.

## 5. Message contract, v1

Full details are in `docs/messaging.md`. The machine-readable schema goes in `contracts/telemetry.v1.schema.json` (from step 2).

## 6. Services

### simulator (Python)
- uv + aiomqtt (asyncio). Each drone is one asyncio task. asyncio debug mode is on in development.
- A config file lists the drones (id, mode, home base, route). The file format is decided in step 3.
- Modes: `patrol` loops along the Turia park; `waypoints` flies between fixed points; `random` wanders inside a box over Valencia.
- Battery drains while flying. At low battery the drone returns to base, charges, then flies again.

### Mosquitto (broker)
- Official Docker image, config in `infra/mosquitto/`.

### gateway (Node + TypeScript)
- pnpm, strict TypeScript, `ws`.
- A **telemetry source** interface with an **MQTT adapter** (NATS and Kafka adapters come later).
- Validates every message against the JSON Schema and drops bad ones with a log line.
- Logs latency (median and slowest 5%, every 10 s) and gaps in `seq`.

### web (React)
- Vite + React + TypeScript, pnpm. MapLibre + OpenFreeMap, centred on Valencia.
- One live marker per drone, plus a side list (id, mode, state, battery).

## 7. Agent setup (grows with the code)

| Piece | Where | When |
|---|---|---|
| Context file for every agent | `AGENTS.md` (+ `CLAUDE.md` pointer) | Step 0 ✓ |
| Permissions: agent can't read `.env` | `.claude/settings.json` | Step 0 ✓ |
| Git hook: secret scan (Gitleaks via pre-commit) | `.pre-commit-config.yaml` | Step 1 ✓ |
| CI: secret scan (Gitleaks Action) | `.github/workflows/secret-scan.yml` | Step 1 ✓ |
| Claude Code hooks (format, lint) | `.claude/settings.json` + scripts | Decided together once there's code |
| Skills | `.claude/skills/<name>/SKILL.md` | Only when a procedure repeats |
| Subagents | `.claude/agents/<name>.md` | When an isolated job is worth it (e.g. contract review) |
| CI: tests, secret scan, agent PR review, EN/ES docs check | `.github/workflows/` | Designed together, after the first tests exist |

## 8. Decisions log

| Decision | Choice | Why |
|---|---|---|
| Device ↔ ground messaging | MQTT (Mosquitto) | Built for devices on unreliable networks |
| Backend bus (Tier 2) | NATS | Light, built-in request-reply for commands with acks |
| Folder layout | Flat services | Obvious at a glance |
| Topic design | One topic per drone, full snapshot | Consistent messages, wildcards, per-drone last-will later |
| Telemetry QoS | 0, not retained | A lost reading is replaced a second later; old positions are useless |
| Message contract | JSON Schema in `contracts/` | One source for Python, TS and Go; still readable JSON |
| Python tooling | uv | Fast, has a lockfile |
| Python MQTT client | aiomqtt | asyncio, same model as Node, fits Tier 3 tooling |
| Node packages | pnpm | Jianeng's choice |
| Browser link | `ws` | Learn the real protocol |
| Map | MapLibre + OpenFreeMap | Open source, no API key |
| 3D drones | Three.js, optional after Tier 1 | Real reason to use it, very visual |
| Go | Geofence service in Tier 2; then an optional Go gateway to benchmark against Node | Go gets a real job, then a like-for-like comparison |
| Measuring | Light now (`ts`, `seq`, gateway logs); Prometheus/Grafana or OpenTelemetry later | Measure a baseline before changing anything |
| Agent context | `AGENTS.md` as the source of truth, `CLAUDE.md` points to it | Works across Claude Code, Codex, Cursor… |
| Future experiments | JSON vs Protobuf; NATS vs Kafka; Node vs Go gateway; LLM models compared on cost and reliability | Each one measured against the baseline |
| Secrets | SOPS + age, set up when the first real secret appears (Tier 2) | Free, no account, encrypted in git, key stays outside the repo |
| LLM for agents | Provider behind an adapter: Gemini free tier first, Ollama (local) as fallback | Free; easy to compare models |
| Secret scanning | Gitleaks: pre-commit hook + GitHub Action | Free (MIT), fast; CI catches what local hooks miss |

## 9. Build steps (to-do)

Each step ends runnable, committed and noted in `docs/interview-notes.md`.

- [x] **0 · Skeleton.** AGENTS.md, CLAUDE.md, permissions, `.gitignore`, `.env.example`, docs. *Done when:* Jianeng pushes the first commit to GitHub.
- [x] **1 · Broker up.** Mosquitto in Docker Compose. *Done when:* a message published by hand with `mosquitto_pub` shows up in `mosquitto_sub -t 'fleet/#'`.
- [x] **2 · One drone.** One drone flies waypoints and publishes once a second, plus the first JSON Schema. *Done when:* `mosquitto_sub` shows `drone-01` with `seq` counting up.
- [x] **3 · Five drones.** Config file, all three modes. *Done when:* 5 drones appear. *Experiment:* tick time at 5, 100 and 1,000 drones.
- [ ] **4 · Battery.** *Done when:* a drone goes flying → returning → charging → flying.
- [ ] **5 · Gateway listens.** *Done when:* valid messages are logged and a hand-made bad message is rejected.
- [ ] **6 · Gateway pushes.** *Done when:* `wscat` shows the live stream and the gateway logs latency.
- [ ] **7 · Static map.** *Done when:* the browser shows Valencia.
- [ ] **8 · Live drones.** *Done when:* 5 markers move and the side list updates.
- [ ] **9 · One command.** *Done when:* `docker compose up` from a clean clone shows step 8.

## 10. Open decisions

1. **Tier order after Tier 1**, given the interview is soon. Proposal: a small read-only MCP server right after Tier 1, then a slim Tier 2, then Tier 3.
2. **Hooks:** which ones, decided together at step 2.
