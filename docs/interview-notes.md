# Interview notes

One or two lines per step: the concept, the decision, the trade-off.

## Step 0 · Skeleton

- **Context engineering:** an agent only knows what's in its context. `AGENTS.md` is the open, tool-agnostic onboarding file (Codex, Cursor, Copilot… read it). `CLAUDE.md` just imports it, so there's one source of truth and nothing gets duplicated.
- **Defense in depth for secrets:** `.gitignore` keeps `.env` out of git, and `.claude/settings.json` denies the agent from even reading it. Instructions in AGENTS.md *ask* the agent to behave; permissions *enforce* it. Trade-off: deny rules can block legitimate reads, so they stay narrow.

## Step 1 · Broker up

- **Broker = post office:** publishers and subscribers never know about each other; they only know topics. That decoupling is why we can add or swap services later without touching the drones. Wildcards: `+` matches one level (`fleet/drones/+/telemetry`), `#` matches everything below (`fleet/#`).
- **Secure defaults, explicit exceptions:** Mosquitto 2 refuses connections until you configure a listener. We allow anonymous access *only* because the port is bound to `127.0.0.1`. Trade-off: simple local dev now, login in Tier 2 when commands make it matter.

## Step 1b · Secret scanning

- **Git hook vs agent hook:** a git pre-commit hook guards *every* commit (human or any AI tool). A Claude Code hook guards the *agent's actions* (before/after a tool call) and only works in Claude Code. Secret scanning belongs in git, so it protects against every source.
- **Two layers:** Gitleaks as a pre-commit hook (fast, scans only staged changes, but can be skipped or not installed) + Gitleaks in GitHub Actions (scans full history on every push). Trade-off: occasional false positives, handled with an allowlist rather than by disabling the scan.

## Step 2 · One drone

- **Ports and adapters:** the drone code calls a `TelemetryPublisher` interface; `MqttTelemetryPublisher` is the only file that imports aiomqtt. Reconnects live in the adapter, so the drone keeps flying while the broker is down and dropped messages show up as gaps in `seq`. Trade-off: one more file, but swapping MQTT for NATS/Kafka touches one place.
- **Contract testing:** Pydantic builds messages (typed, snake_case in Python, camelCase on the wire) and a test validates its output against the shared JSON Schema. The neutral schema stays the source of truth; CI fails if Python drifts from it. Testing strategy: test behaviour and contracts at the boundaries, not every line.

## Step 3 · Five drones

- **Config as data, not code:** the fleet shape (which drones, which modes, which routes) moved from `main.py` into `fleet.toml`. Anyone can add a drone without touching Python; the loader validates with Pydantic so a typo fails loudly at startup instead of silently later. TOML picked over YAML because it's stdlib (`tomllib`, no new dep) and supports comments — YAML would have been friendlier but costs a dep for a file that's barely more than a list of tables.
- **Strategy pattern over branching:** three movement modes (`waypoints`, `patrol`, `random`) each own their own state behind one `Movement` protocol. `Drone.advance()` just delegates. An `if mode ==` chain would have been fewer files, but mode-specific state (next-waypoint index, ping-pong direction, current random target) would leak into `Drone`. Trade-off: one extra file, but adding a new mode (e.g. `follow`) is adding a class, not editing `Drone`.
- **Baseline before tuning:** the tick benchmark (5/100/1000 drones, MQTT excluded on purpose to isolate CPU) measures ~5 µs/drone — 1000 drones costs ~5.5 ms per tick, well inside the 1 s budget. Recorded so Tier 2 changes (NATS, Postgres writes) have a before/after number.

## Agent workflow · skill + hook

- **Skill when a procedure repeats:** after doing the same step ritual three times, it became the `build-step` skill. Skills load lazily (only name + description sit in context until needed), so they cost almost nothing until used. Trade-off: one more file to keep current.
- **Deterministic hook vs instruction:** "format your code" in AGENTS.md depends on the model remembering; a PostToolUse hook runs ruff after every edit, always. Same ruff check runs in CI, so hand edits are covered too.
- **Protected config:** agent config that can execute code (`.claude/` hooks, CI workflows) is reviewed and placed by a human, not written blindly by an agent.
