---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend
  - frontend
---

# Security model and known gaps

Authentication, authorization, roles, permissions and tenant isolation are absent. Anyone able to reach the API can read all saved artifacts and invoke mutations, including simulated approvals/scenarios. CORS limits cooperating browser origins; it is not authentication. Bind locally; a public service requires a separate security design.

Secrets: dotenv loads backend/.env with override=False; provider calls read the server environment. `.gitignore` excludes dotenv files except examples, but **frontend/.env is already tracked**. Ignore rules do not untrack it. Its values were not inspected during this audit. Historical plans mention an exposed provider credential; revocation status cannot be established from the current code. Review via a redacting secret scan and provider account process, never by copying values into documentation.

Sensitive data: product briefs, facts, review text, supplier notes, results and exports reside as plaintext JSON in local SQLite. Input limits/CSV parsing are implemented; automatic personal-data scrubbing, access audit, deletion endpoints, encryption and retention schedules are not. Voice prompts prohibit identifiers in findings, but original reviews still persist and can be sent to the provider.

Input/output: Pydantic models and domain checks validate most shapes, ranges, IDs and currency behavior. User/source text is explicitly untrusted in provider prompts. Schema/source-ID checks do not prove semantic correctness. Backend uses parameterized values in SQL; table names are interpolated from internal constants and must never become user-controlled.

Audit/abuse: legacy run events record workflow state, not actor identity or tamper resistance. There are no request IDs, security audit sink, API rate limits or worker heartbeat. Errors are largely sanitized, but health exposes configuration status and model name. Review generated artifacts before sharing. [Technical debt](../plans/technical-debt.md) tracks evidence and next steps; [engineering security](../engineering/security.md) sets contribution rules.
