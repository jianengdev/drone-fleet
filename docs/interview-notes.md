# Interview notes

One or two lines per step: the concept, the decision, the trade-off.

## Step 0 · Skeleton

- **Context engineering:** an agent only knows what's in its context. `AGENTS.md` is the open, tool-agnostic onboarding file (Codex, Cursor, Copilot… read it). `CLAUDE.md` just imports it, so there's one source of truth and nothing gets duplicated.
- **Defense in depth for secrets:** `.gitignore` keeps `.env` out of git, and `.claude/settings.json` denies the agent from even reading it. Instructions in AGENTS.md *ask* the agent to behave; permissions *enforce* it. Trade-off: deny rules can block legitimate reads, so they stay narrow.
