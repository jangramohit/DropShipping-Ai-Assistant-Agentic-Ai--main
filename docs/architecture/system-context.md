---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# System context and trust boundaries

The operator enters product briefs, facts, costs, reviews and launch dates in a browser. The React application sends JSON over HTTP to a local FastAPI server. The server writes local SQLite records and sends permitted research/campaign/review context to Groq over HTTPS in live mode. It also reads the public Google Trends India RSS feed over HTTPS. The browser receives saved JSON artifacts and can copy/export them.

Boundaries:

- Browser → API: untrusted text, numeric inputs, URLs/record IDs and CSV text. Pydantic and feature validators enforce shapes/limits. CORS is configured for selected origins, but there is no identity or authorization check.
- API → provider: key stays in server environment; output must pass schemas plus feature-specific citation/platform/budget checks. Prompts label user/source text untrusted. This is not proof against all semantic hallucinations or prompt injection.
- API → SQLite: filesystem permissions protect all records; no tenant IDs, encryption or deletion/retention policy is implemented.
- Operator → exported JSON/clipboard: exports may contain supplied facts/reviews. Review content before sharing. No other user is automatically messaged.

Internal components communicate by Python calls and SQLite transactions. There is no webhook/event bus, payment processor, supplier connector, advertising account connector or email service. Synthetic scenario requests are local API events, not external delivery notifications. [Integrations](integrations.md) covers exact endpoints/configuration and [security model](security-model.md) covers gaps.
