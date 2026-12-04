---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Secure contribution rules

The [security model](../architecture/security-model.md) is the current implementation boundary. Keep the local API bound to loopback. Do not imply CORS or approval hashes authenticate operators. Public hosting, multi-user use or real commerce requires explicit design and acceptance criteria before implementation.

- Keep GROQ_API_KEY in server environment/ignored dotenv only. Frontend environment variables are bundled and public. The context checker prevents adding frontend references to the provider key; it is not a general secret scanner.
- Never paste dotenv values, credentials, raw provider errors, actual customer reviews or production databases into documentation, commits or fixtures. Use synthetic test text. Do not enumerate secret environment values during debugging.
- Preserve validation of request ranges, review limits/CSV shape, citation membership, platform sets and approval version/hash/expiry. Treat prompts as untrusted-content handling, not a full security boundary.
- Keep SQL values parameterized and table names internal. Test DB changes against disposable copies; do not modify normal records for a documentation task.
- Reviews/briefs may be sent externally. Remove personal information before input; review exports before sharing. No automated redaction or retention enforcement exists.
- Do not execute Git activity helpers, publish ads, contact suppliers or call paid providers as incidental verification.

Credential concerns and plaintext storage are recorded in [technical debt](../plans/technical-debt.md). For a suspected incident follow [incident response](../runbooks/incident-response.md); historical key-removal claims do not establish revocation.
