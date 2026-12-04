---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# Dependency boundaries

Observed direction: browser components → HTTP API; API/worker → feature services → provider/domain/store; provider/trends → httpx. Python relative imports and browser imports are listed in the [generated graph](../generated/dependency-graph.md). Domain math does not need an HTTP client; catalogue data is local; UI must not import server implementation or credentials.

Contribution rules enforced by context validation:

- Production backend modules must not import the backend test package.
- Relative frontend imports must stay in frontend/src (no server imports through paths).
- Frontend source must not reference GROQ_API_KEY or GOOGLE_API_KEY; server credentials cannot enter the browser bundle.

These are modest boundary checks, not a dependency security audit or full JS parser. No separate service/package boundaries are imposed on the flat backend. main.py currently coordinates multiple domains and voice directly edits launch tasks; that observed coupling is documented rather than falsely prohibited. New libraries must have a concrete task need; use standard library tooling for context maintenance. Do not upgrade dependencies merely while writing documentation.
