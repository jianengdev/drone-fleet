# Interview notes

One or two lines per step: the concept, the decision, the trade-off.

## Step 0 · Skeleton

- **Context engineering:** an agent only knows what's in its context. `AGENTS.md` is the open, tool-agnostic onboarding file (Codex, Cursor, Copilot… read it). `CLAUDE.md` just imports it, so there's one source of truth and nothing gets duplicated.
- **Defense in depth for secrets:** `.gitignore` keeps `.env` out of git, and `.claude/settings.json` denies the agent from even reading it. Instructions in AGENTS.md *ask* the agent to behave; permissions *enforce* it. Trade-off: deny rules can block legitimate reads, so they stay narrow.

## Step 1 · Broker up

- **Broker = post office:** publishers and subscribers never know about each other; they only know topics. That decoupling is why we can add or swap services later without touching the drones. Wildcards: `+` matches one level (`fleet/drones/+/telemetry`), `#` matches everything below (`fleet/#`).
- **Secure defaults, explicit exceptions:** Mosquitto 2 refuses connections until you configure a listener. We allow anonymous access *only* because the port is bound to `127.0.0.1`. Trade-off: simple local dev now, login in Tier 2 when commands make it matter.
