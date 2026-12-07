---
name: build-step
description: Build the next step of the drone-fleet plan the project's way (learning mode, decisions by Jianeng, tests, docs, interview notes). Use when asked to start, build or continue a step from docs/tier-1-spec.md (e.g. "/build-step 3").
---

# Build a step

Every step follows the same procedure so nothing is forgotten and each step stays small, runnable and explainable.

## 1. Before coding

1. Read the step in `docs/tier-1-spec.md` (goal + "done when") and any files it touches.
2. Research current best practice for anything new (official docs first).
3. List the decisions the step needs. For each: 2–3 options, one-line trade-offs, a recommendation. **Ask Jianeng for his view first, then wait for his choice.** Never decide libraries, patterns, layouts or schemas alone.
4. Explain in plain words: what we build, the concept it teaches, why this approach.

## 2. While coding

- Follow the design principles in `AGENTS.md` (clarity, ports and adapters, one contract, `ts` + `seq`, config from env).
- Comment the *why*, not the *what*.
- Message shape changed? Update `contracts/*.schema.json` **and** `docs/messaging.md` together, plus the contract test.

## 3. Definition of done (check every box)

- [ ] Tests for the new behaviour, and the whole suite passes (`uv run pytest` / the service's test command).
- [ ] Code is formatted (the PostToolUse hook does Python; run the formatter for other languages).
- [ ] It actually runs: verify the step's "done when" yourself and show the evidence (output, logs).
- [ ] Docs updated: the service README (what it does, how to run, publishes/subscribes), root `README.md` if the way to run changed, and the step's checkbox in `docs/tier-1-spec.md`.
- [ ] 1–2 lines appended to `docs/interview-notes.md` (concept, decision, trade-off).
- [ ] No secrets anywhere; never bypass git hooks.

## 4. Hand over

1. Short summary of what changed and how to try it (commands), plus a tiny experiment if the concept is new.
2. A conventional commit message (`feat:`, `fix:`, `docs:`, `chore:`…). Jianeng commits.
3. **2 interview-style check questions.** Wait for his answers and correct gently.
