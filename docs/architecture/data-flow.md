---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app/main.py
  - backend/app/voice.py
  - backend/app/store.py
---

# Request, queue and recovery flows

Creation: browser validates fields → Pydantic/API validation → creation idempotency key/fingerprint lookup → insert queued document and request record in one SQLite transaction → HTTP 202. Research/campaign/voice provider configuration is checked before new live work is admitted. Legacy run creation admits work even without a key; its worker then fails visibly. Launch/performance operations complete synchronously with HTTP 201.

One worker checks queues in strict order: voice, research reports, campaigns, legacy runs. Within each domain it scans insertion order for QUEUED. It commits RUNNING, releases the transaction, calls the feature service, then saves SUCCEEDED/FAILED (or legacy WAITING_APPROVAL/NEEDS_REVIEW). Provider I/O occurs outside those queue transactions. Continual higher-priority traffic can starve lower queues. Unhandled database/loop errors can terminate the background task without changing health output.

Startup: RUNNING reports/campaigns/voices return to QUEUED. Current india-v2 RUNNING runs return to QUEUED; unfinished older runs become FAILED with legacy_input, rather than reinterpreting USD inputs. Retried work repeats the feature operation; a crash after a provider response but before save can repeat a billable call. There is no durable graph checkpoint or exactly-once inference guarantee.

Discovery: snapshot public RSS (also in demo mode) → generate fixed samples or Groq ideas → validate citation membership/budget → persist sources/result/inference metadata. Campaign: calculate contribution → template or Groq generation → check requested platform coverage → persist. Voice: trim/deduplicate/validate review input before queue → sample or Groq analysis → validate review IDs and count unique support → persist. Voice currently discards provider metadata returned by generate.

Browser polling reads saved data; research/campaign IDs are represented in URLs. Customer Voice selects from a saved list; launch tasks are saved by explicit update. Research-to-selling links reference report/idea, transferring name/audience/language while leaving facts and price for confirmation.

Legacy purchase: graph proposes eligible cheapest offer → operator sends version/hash/decision → endpoint verifies waiting state, expiry and offer state → inserts order and updates run in one transaction. Duplicate same decision returns existing state. Expired approval saves a fresh proposal then returns conflict. Scenario event fingerprints prevent reprocessing the same event ID; delivery transitions mutate the simulated order and run timeline in the same transaction. Scenario routes are not restricted to demo mode.

There is no authentication/session flow, file blob store, payment flow, notification transport or deployment synchronization. CSV is read as text in the browser, then submitted as JSON; original reviews persist in SQLite. See [security](security-model.md) before changing retention or exposure.
