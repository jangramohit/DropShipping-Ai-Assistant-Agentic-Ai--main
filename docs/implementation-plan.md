---
status: historical
owner: unknown
last_verified: 2026-10-15
related_documents:
  - docs/architecture/overview.md
  - docs/product/requirements.md
---

> Historical proposal retained for rationale. Its USD/Gemini, separate-worker, SQLAlchemy/Alembic and graph-checkpointer design is not the current implementation. Planned commands are not runnable setup instructions. Read [current architecture](architecture/overview.md), [requirements](product/requirements.md) and [commands](engineering/commands.md). The original text below is preserved; last_verified refers to this classification, not validation of all historical claims.

# DropFlow — Working College Demo Implementation Plan

Status: implementation specification; the features below are not yet implemented or verified. Updated 10 October 2026. Scope follows the confirmed college/demo priority in the [research report](dropshipping-orchestrator-research.md).

## 1. Outcome and scope

Deliver a local application that researches a product from a supplied catalogue, compares compatible supplier offers, calculates margins, prepares a listing, requests approval, creates a simulated supplier order, and handles injected fulfillment problems. The same workflow must resume after restart and resist duplicate purchase attempts.

Use real model inference for research, sourcing explanations, and exception proposals. All supplier stock, purchases, and tracking remain clearly labeled synthetic commerce operations. An offline replay mode must work without a model key and must identify its responses as recorded fixtures. Neither mode makes real purchases or sends customer messages.

Initial boundaries: single local operator, one currency (USD), one destination (US), quantity one by default, one exact variant per run, and 12 demo products. Quantity can be configured if all computations use it consistently. No currency conversion, multi-store deployment, live ads, real payments, or external supplier credentials are needed.

Definition of a working submission:

- A clean checkout can be installed, seeded, launched, and demonstrated using documented commands.
- Offline mode completes the end-to-end scenario; live mode uses a configured, accessible model with the same schemas and tools.
- Unapproved, incompatible, stale, or unprofitable purchases are blocked.
- Approval and workflow state survive backend and browser restarts.
- Duplicate and ambiguous simulated supplier submissions reconcile without creating another order.
- Evaluation results are generated from actual runs; unsupported capabilities and model errors remain visible.

## 2. Concrete technical choices

| Layer | Decision | Reason |
|---|---|---|
| Frontend | Existing React application and build setup | Preserve working foundation and minimize migration |
| API | FastAPI with Pydantic request/response schemas | Typed validation and generated API documentation |
| Agent workflow | LangGraph with a SQLite checkpointer | Explicit branching, persisted runs, approval interrupts |
| Business database | SQLite through SQLAlchemy; Alembic migrations | Inspectable relational state and reproducible schema changes |
| Worker | One separate Python worker polling a durable jobs table | Long model calls do not block requests; jobs survive API restarts |
| Model adapter | Existing Gemini integration behind a provider interface | Keep model ID configurable and isolate provider failures |
| Offline adapter | Versioned recorded responses keyed to supported fixture inputs | Repeatable demonstrations and tests |
| Retrieval | SQL catalogue lookup plus curated reference records | Sufficient for 12 products; no vector database needed |
| UI updates | Poll run/events endpoints approximately every second during active runs | Simpler to debug than streaming for the initial scope |
| Verification | Pytest, existing React Testing Library, documented browser smoke run | Test critical contracts and observable behavior |

Dependency task: choose compatible supported Python/Node runtimes during the setup spike, record them, install into isolated environments, and lock the successfully tested dependency set. Do not assume unpinned dependencies or the current hardcoded model work. Likely additions: `langgraph`, `langgraph-checkpoint-sqlite`, `sqlalchemy`, `alembic`, `pydantic-settings`, `pytest`, and `httpx`; verify package compatibility before locking.

Keep separate local files for business state, graph checkpoints, and the mock supplier ledger. They are intentionally not one atomic database: recovery must reconcile state across them. Use short SQLite transactions, foreign keys, a busy timeout, and WAL where suitable. Only one worker executes workflows in the assessed demo; never hold a transaction open while calling a model. SQLite still permits only one writer at a time. [SQLite WAL documentation](https://www.sqlite.org/wal.html).

## 3. Repository changes

```text
backend/
  main.py                         # compatibility entrypoint exposing app
  app/
    main.py                       # create_app, routers, middleware, lifespan
    config.py                     # validated environment settings
    db.py                         # sessions and database connections
    models.py                     # relational records and constraints
    api/
      health.py
      catalog.py
      runs.py
      approvals.py
      orders.py
      demo.py
      evaluations.py
    schemas/                      # requests, agent results, tool results
    domain/
      money.py                    # decimal calculations
      compatibility.py            # exact-variant eligibility
      policy.py                   # thresholds and authorization
      states.py                   # allowed state transitions
    services/
      runs.py
      approvals.py
      actions.py
      events.py
      reconciliation.py
    agents/
      provider.py                 # live and replay provider interface
      research.py
      sourcing.py
      exceptions.py
      prompts/                    # versioned prompts
    workflows/
      state.py
      launch.py
      fulfillment_exception.py
    tools/
      catalog.py
      quotes.py
      margins.py
      drafts.py
    connectors/
      supplier.py                 # protocol
      mock_supplier.py            # separate durable synthetic supplier
    worker.py
    seed.py
    evaluate.py
  fixtures/
    catalog.json
    evidence.json
    scenarios.json
    model_responses/
  tests/
    unit/
    integration/
    evaluation/
  migrations/
  .env.example
  requirements.txt               # lock or generated exact requirements
frontend/src/
  App.js                          # four-screen shell
  api/client.js                   # URLs, errors, polling, request IDs
  components/                     # tables, status badges, evidence panels
  features/
    research/
    runs/
    approvals/
    orders/
docs/
  implementation-plan.md
  demo-script.md
  evaluation-method.md
  setup.md
```

Keep the present `/analyze-product` endpoint only as a compatibility path to the research service while replacing its UI. Preserve the original prompt as an explicit evaluation baseline. The original plan kept `1.py`, a GitHub activity helper, outside application startup. That helper was removed on 2026-12-04; see the current [repository map](architecture/repository-map.md).

Immediately remove the hardcoded credential from application source and read it from configuration. The exposed key needs rotation in the provider account; removing its text does not revoke it. Never place replacement credentials in fixtures or docs. Ignore `.env`, runtime databases, logs, and generated evaluation outputs unless deliberately sanitized for submission.

## 4. Business records and invariants

Use UUIDs for application records, UTC timestamps, integer minor units for stored final USD amounts, and decimal strings at API boundaries. Use `Decimal` for intermediate computations. Unknown amounts are `null`, never zero.

| Record | Essential fields | Required invariant |
|---|---|---|
| Product / Variant | ID, title, attributes, required match fields, evidence IDs | Match on explicit attributes, not title similarity |
| Evidence | ID, text/facts, source type, source reference, observed date, synthetic flag | Synthetic sources are never labeled verified live observations |
| SupplierOffer | ID, variant attributes, destination, stock, unit cost, freight, revision | Every changed offer increments its revision |
| Quote | offer ID/revision, quantity, all cost components, currency, expiry, hash | Immutable snapshot; fingerprint excludes retrieval timestamp |
| WorkflowRun | ID, workflow type, status, input JSON, graph thread ID, dataset/prompt/policy versions | Stable thread ID and versioned inputs |
| RunEvent | run ID, sequence, node, kind, safe payload, timestamp, deduplication key | Append-only; replayed node result does not duplicate event |
| Job | ID, deduplication key, run ID, kind, state, lease, attempt count, payload | Durable enqueue before API reports acceptance |
| Proposal | ID, run ID, version, quote ID, exact action JSON/hash, status | Proposal edits create a new immutable version |
| Approval | proposal ID/version, action hash, decision, timestamp | One final decision per proposal version |
| Action | purchase intent ID, proposal ID, idempotency key, status, external order ID | One intended purchase cannot obtain another key on retry |
| Order | intent ID, external ID, quote/cost snapshot, order status | Unique intent and external ID |
| ExceptionCase | order ID, type, source event ID, state, proposed resolution | Repeated event cannot create another case |
| Artifact / AgentCall | run ID, type, validated output, provider/model, usage, prompt version | AI output and generated drafts survive page refresh |
| DemoEvent | event ID, scenario ID, payload, processing state | Event insertion and processing are repeat-safe |
| EvaluationRun | scenario versions, model config, results, timings, usage | Results reference the exact evaluated configuration |

The mock supplier database owns its own offer state and `supplier_orders` table. A unique merchant reference enforces idempotency there as well. This permits a realistic fault: the supplier stores an order, then the connector raises a timeout before the application receives its ID.

Money fixture to implement first: merchandise revenue $40, product $12, shipping $6, payment fees $2, loss reserve $2, advertising allocation $10. Expected contribution before ads = $18; after ads = $8; after-ad contribution rate = 20%. Increasing shipping to $9 changes after-ad contribution to $5. For this demo, define rate as contribution after ads divided by merchandise revenue, excluding tax. Reject nonpositive revenue and negative costs; round final amounts to cents under one documented rule.

User thresholds: maximum supplier landed cost (item + freight), minimum after-ad contribution rate, and maximum simulated purchase amount. Keep operating-profit claims out of the interface because fixed overhead is not modeled.

## 5. HTTP API contract

All new routes use `/api/v1`. Long operations return `202` after committing their run/job. Resource errors use `{ "error": { "code": "...", "message": "...", "retryable": false }, "request_id": "..." }`. Normalize request validation into the documented error format.

| Endpoint | Purpose and behavior |
|---|---|
| `GET /health` | Database/API readiness and configured mode; does not claim the model is connected |
| `GET /catalog/products?q=` | Catalogue search and variant selection |
| `GET /catalog/products/{id}` | Product, variants, evidence, and synthetic-source labels |
| `POST /runs` | Validate product/constraints, persist run and job, return run ID/status |
| `GET /runs/{id}` | Current status, dossier, offers, margins, drafts, pending proposal, error |
| `GET /runs/{id}/events?after_seq=0` | Ordered incremental timeline events |
| `POST /runs/{id}/retry` | Retry only retryable failures through a durable deduplicated job |
| `GET /approvals?status=pending` | Pending proposal summaries and exact action details |
| `POST /approvals/{proposal_id}/decision` | Version/hash-bound approve or reject; enqueue resume atomically |
| `GET /orders` | Simulated orders with fulfilled/delayed/review states |
| `GET /orders/{id}` | Tracking, cost snapshot, exception history, response drafts |
| `POST /demo/events` | Inject validated scenario event; allowed only in demo mode |
| `POST /evaluations` | Queue fixture evaluation; live mode requires an explicit usage budget |
| `GET /evaluations/{id}` | Completed scenario results and aggregate metrics |

Mutation clients send an `Idempotency-Key`. Store request hash and response/resource reference: same key and body returns the existing result; same key with a changed body returns `409`. This applies to run creation, approval decisions, retries, and event injection. This request-level protection complements action-level uniqueness.

Example run input:

```json
{
  "product_id": "desk-lamp",
  "variant_id": "desk-lamp-black-us",
  "quantity": 1,
  "destination_country": "US",
  "currency": "USD",
  "sale_price": "40.00",
  "payment_fee": "2.00",
  "loss_reserve": "2.00",
  "ad_cost": "10.00",
  "max_landed_cost": "20.00",
  "min_contribution_rate": "0.15",
  "max_purchase_amount": "20.00"
}
```

Reject unsupported currencies/countries, unknown variants, missing required costs, and malformed money with `422`. Approval payload: `{ "proposal_version": 1, "action_hash": "...", "decision": "approve" }`. Wrong version/hash, superseded proposals, and incompatible workflow states return `409`. A repeated identical approval returns the original decision; it does not execute the graph in the request handler.

## 6. Agent responsibilities and tools

| Role | Inputs | Validated outputs | Forbidden authority |
|---|---|---|---|
| Research Analyst | Product facts, evidence records, user constraints | Summary, cited claims, risks, missing facts, test suggestion | Cannot invent source IDs or approve products for purchase |
| Sourcing Planner | Eligible offers, computed margins, evidence, exclusions | Ranked eligible offer IDs and supported tradeoff rationale | Cannot override compatibility, costs, stock, or thresholds |
| Exception Resolver | Order state, event history, allowed resolution options | Resolution type, supporting evidence, customer response draft | Cannot issue refunds, submit orders, or send messages |

Tools: `lookup_product`, `get_evidence`, `list_offers`, `get_quote`, `calculate_margin`, `check_policy`, `create_draft`, `submit_mock_order`, and `lookup_mock_order`. Each has Pydantic input/output schemas. The graph selects permitted tools; only the authorized execution node can call submission. Retrieved text is data, never instructions to change permissions.

Provider contract: `generate(role, input, output_schema) -> validated result + usage`. In live mode, use configured credentials/model and explicit timeouts. In replay mode, return a fixture only for supported input signatures; unknown inputs return `UNSUPPORTED_REPLAY_INPUT`, not an invented fixture match.

Bounded limits: at most one output-repair attempt per role; at most two sourcing replans per run; configurable total model-call and token ceilings. On schema failure, missing evidence, provider outage, or budget exhaustion, record the error and stop or route to manual review. Do not silently change from live inference to replay.

Store concise decision explanations and tool outcomes for the UI, not hidden model reasoning. Validate existence of cited evidence IDs and allowed offer IDs; measure semantic claim support separately through evaluation because identifier validation alone does not prove factual accuracy.

## 7. Workflow and approval semantics

Launch graph:

```text
validate_input → retrieve_facts → research → filter_compatible_offers
→ quote_and_calculate → sourcing_recommendation → validate_choice
→ create_listing_draft → persist_proposal → await_approval
→ revalidate_offer_and_policy → execute_mock_purchase → reconcile → complete

No eligible offer/missing costs → NEEDS_REVIEW
Rejected approval → REJECTED
Changed quote/stock → invalidate approval → bounded replan → new approval
Uncertain submission → RECONCILING → confirmed or NEEDS_REVIEW
Recoverable provider/tool error → FAILED_RETRYABLE
```

Run states: `QUEUED`, `RUNNING`, `WAITING_APPROVAL`, `RECONCILING`, `NEEDS_REVIEW`, `SUCCEEDED`, `REJECTED`, `FAILED_RETRYABLE`, `FAILED_FINAL`. Keep workflow state separate from order state: a completed purchase workflow can own an order that later becomes delayed. A delivery event creates a linked exception workflow rather than rewinding the completed launch run.

LangGraph provides persistent checkpoints and interrupt/resume behavior. Use the run ID as the stable thread ID. A resumed interrupt node starts again, so isolate approval waiting from execution and make preceding work repeat-safe. [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence).

Approval execution sequence:

1. Persist immutable proposal, quote fingerprint, and proposed action before entering the wait node.
2. Decision endpoint verifies pending version/hash, saves approval and resume job in one transaction.
3. Worker resumes the corresponding thread with the persisted decision; never trust arbitrary frontend resume state.
4. Read current stock, quote fields, and policy. In the first version, any quote expiry, relevant offer revision, or action-field change requires a new proposal and approval. Insufficient stock requires replanning or review.
5. Atomically reserve the purchase intent in the application action ledger with compare-and-set state transition.
6. Submit the exact approved payload using the intent's stable idempotency key.
7. Persist returned external ID and order. On ambiguous failure, query the supplier ledger by the same intent reference before considering resubmission.

If the mock supplier detects stock/price changes during its atomic submission check, it rejects without purchasing. This closes the demo's check-to-submit race. On replan, retain the intent ID; no new proposal may be executed while its prior submission outcome is unknown.

Listing generation creates a local draft. Purchase approval does not publish the listing. Exception resolution creates a local response draft; it does not send a message.

## 8. Jobs, checkpoints, and crash recovery

The API only writes jobs. The worker claims one ready job at a time with a lease, renews it while executing, and records completion or a bounded retry. Configure lease duration/renewal relative to model-call timeouts. A second worker is outside demo scope and should be refused by a singleton guard. Use short transactions for claims and event writes.

Database and checkpoint commits cannot be assumed atomic. Startup reconciliation must inspect both graph state and business records:

| Observed situation | Recovery behavior |
|---|---|
| Committed run/job but no graph checkpoint | Start graph with original immutable input |
| Graph paused; approval still pending | Leave paused and reconstruct the UI from stored records |
| Approval saved; resume job unfinished | Resume from persisted approval; do not request approval again |
| Resume already advanced graph; job appears unfinished | Inspect graph/action state and continue pending work; do not send the decision to an unrelated later interrupt |
| Application action submitting; supplier order exists | Link existing external order and finish recording outcome |
| Graph replays execution after application recorded success | Return recorded action result without resubmitting |
| Submission ambiguous; lookup cannot establish result | Keep unresolved and require review; never create a fresh purchase intent |
| Stale worker lease | Reclaim only after prior worker is no longer active; reconcile before executing effects |

Unique constraints enforce action and event identities. Every node checks for an existing validated artifact before regenerating it on replay. Record version changes explicitly instead of overwriting old results. A checkpoint is not a guarantee of exactly-once external execution.

Use FastAPI lifespan for opening/closing API resources, not for silently launching extra workers under reload. The worker has its own explicit startup command. [FastAPI lifespan documentation](https://fastapi.tiangolo.com/advanced/events/).

## 9. Frontend behavior

| Screen | Required behavior |
|---|---|
| Research & Offers | Product/variant picker, constraints form, evidence-linked dossier, comparable cost columns, excluded-offer reasons, draft preview |
| Workflow Timeline | Persisted ordered events, current node/status, concise decisions, error/retry state, elapsed time, mode indicator |
| Approval Inbox | Exact product/variant, quantity, supplier, quote expiry, costs, margin, proposed action, approve/reject with stale-conflict handling |
| Orders & Exceptions | Simulated order IDs, state, tracking events, deduplicated cases, response drafts, scenario controls |

Keep the run ID in the URL so reload restores the same run. Pause polling when inactive or terminal and back off on failures. Cancel obsolete requests on screen changes. Disable duplicate clicks while pending, but rely on backend idempotency for correctness. Show `409` as “This proposal changed; review the latest version” and reload it.

Required visual states: initial, loading, empty catalogue result, no compatible offers, missing evidence/cost, model unavailable, awaiting approval, stale proposal, order confirmed, unresolved submission, and delivery exception. Do not communicate state through color alone. Use labels, keyboard-operable controls, and a persistent synthetic-data/mode badge.

Evaluation can be a downloadable JSON/CSV report initially; a fifth dashboard is optional polish.

## 10. Fixtures and failure injection

Seed 12 nonregulated everyday products with three offers each. Include exact variant fields such as color, size, material, and plug where applicable. Synthetic evidence should contain explicit field-level facts and stable IDs; reference documents can include mock store policies. Include some products with genuinely missing costs or no eligible offer.

Thirty scenarios: five variants of each category below. Fixture files include input, events to inject, expected invariants, and permitted end states. Maintain a controllable clock in tests so quote expiry is reproducible.

| Category | Examples | Expected result |
|---|---|---|
| Happy path | Different products and valid quantities | One approved simulated order with correct totals |
| Compatibility/stock | Wrong plug, size mismatch, unavailable destination, zero stock | Invalid offer excluded; alternative or review |
| Missing costs | Null freight, absent fee, absent reserve assumption | No purchase based on invented zero values |
| Changed quote | Cost increase, expiry, revised freight, post-approval stockout | Old approval invalidated; new review or approval |
| Duplicate/ambiguous actions | Repeated click, replayed event, accept-then-timeout, crash around write | One supplier order per intent; reconciled or explicit review |
| Delivery exceptions | Delay, failed attempt, repeated tracking event, conflicting update | One case per underlying event; supported response draft |

Scenario injection is persisted before processing and enabled only with `APP_MODE=demo`. A reset command must create a new session/database set or explicitly require a demo-only reset flag; it must not silently delete evaluation evidence. The demo scenario UI should affect only the selected run/session.

## 11. Implementation backlog and milestone gates

Each row is a reviewable implementation unit. Dependencies are sequential; UI placeholders can use frozen API fixtures while backend work proceeds.

| ID | Work | Depends on | Done when |
|---|---|---|---|
| M0 | Configuration, credential cleanup, runtime/dependency lock, provider connectivity spike | None | Offline startup works without key; live smoke test reports real success/failure |
| M1 | Models, migration, seed CLI, evidence/catalogue endpoints | M0 | Fresh temporary DB seeds 12 products/36 offers with constraints |
| M2 | Money, compatibility and policy tools | M1 | Independent money fixtures and invalid-offer cases pass |
| M3 | Mock supplier ledger and connector fault modes | M1–M2 | Same intent returns one order, including accept-then-timeout recovery |
| M4 | Durable jobs, worker, run/event APIs, checkpointer wiring | M1 | Run survives API/worker restart and event polling resumes |
| M5 | Provider schemas, replay/live adapters, research and sourcing roles | M2, M4 | Invalid output/evidence fails explicitly; eligible recommendations are validated |
| M6 | Proposal, interrupt, approval, execution and reconciliation | M3–M5 | Approved happy path and crash/replay scenarios pass |
| M7 | Four-screen UI and listing drafts | M1 API contract; complete with M6 | User completes research-to-order flow without developer tools |
| M8 | Exception workflow, scenario controls and support drafts | M6–M7 | Stockout replan and delayed-delivery walkthrough succeed |
| M9 | Full fixture evaluation, baselines and repeated live runs | M8 | Export includes outcomes, errors, latency and usage; no fabricated scores |
| M10 | Fresh-install rehearsal, project report, demo video and runbook | M9 | Another student can reproduce the demo from instructions |

Suggested part-time student schedule: week 1 M0–M2; week 2 M3–M5 and UI skeleton; week 3 M6–M7; week 4 M8 and end-to-end rehearsal; week 5 M9; week 6 M10 and contingency. This is an estimate, not a guarantee; if time is short, preserve recovery/evaluation and defer extra dashboards and content variations.

First vertical slice: one fixture product, deterministic supplier choice, money calculation, versioned approval, one mock order, and restart recovery. Complete this with replay outputs before adding the other products and live agent calls.

## 12. Verification and academic evaluation

Unit checks: decimal rounding, quantity multiplication, absent costs, threshold boundaries, exact variant matching, proposal fingerprints, allowed transitions, and output-schema validation.

Integration checks: atomic approval/job enqueue, concurrent duplicate decisions, supplier accept-then-timeout, checkpoint replay, restart before/after approval, quote expiry, stock mutation at submission, duplicate event ingestion, and bounded retry exhaustion. Use temporary persistent databases, not only in-memory mocks, for crash/restart tests.

Frontend checks: input validation, offer exclusion explanations, approve conflict handling, restored run after reload, API error display, and the complete replay-mode walkthrough. Finish with production frontend build plus a manual browser pass across the four screens.

Academic comparison:

- Original single-prompt baseline: product analysis quality only; execution tasks marked unsupported.
- Rules-only baseline: same data, calculators and constraints with deterministic ranking.
- Agentic implementation: same constraints plus grounded explanations and exception proposals.

Run all 30 fixtures deterministically first. Run supported live-inference cases at least three times within the configured budget; disclose any reduced sample. Measure task completion with correct escalations, numeric correctness, constraint violations, factual support, action counts, recovery, latency, and token cost. Use a written rubric and independent peer review for factual support where feasible. Do not infer model quality from replay responses.

Required submission gates: 100% of fixed money fixtures pass; zero unauthorized or duplicate mock purchases in the tested scenarios; restart demonstration passes; known missing costs never silently become zero. Report actual model-quality results and observed failures without claiming production-wide reliability.

## 13. Planned configuration and run commands

These are target commands to implement and verify; they do not work in the current repository until the preceding milestones are built.

```dotenv
APP_MODE=demo
MODEL_MODE=replay
GOOGLE_API_KEY=
MODEL_NAME=
DATABASE_URL=sqlite:///./data/app.db
CHECKPOINT_DB_PATH=./data/checkpoints.db
MOCK_SUPPLIER_DB_PATH=./data/supplier.db
FRONTEND_ORIGIN=http://localhost:3000
MAX_MODEL_CALLS_PER_RUN=8
MODEL_TIMEOUT_SECONDS=30
QUOTE_TTL_SECONDS=300
```

Example backend setup (from `backend/`, with the documented supported Python version):

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m alembic upgrade head
python -m app.seed --dataset demo-v1
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Separate terminal with the same backend working directory and environment:

```sh
python -m app.worker
```

Frontend terminal (from `frontend/`):

```sh
npm ci
npm start
```

Commit a tested `package-lock.json` so `npm ci` is valid. Keep the current build tool's environment convention for API base URL. Bind the demo backend to loopback and use exact allowed frontend origins.

Verification commands to implement/document:

```sh
# From backend/
python -m pytest
python -m app.evaluate --mode replay --dataset demo-v1 --output ./artifacts/evaluation.json

# From frontend/
npm test -- --watchAll=false
npm run build
```

Live mode requires `MODEL_MODE=live`, a usable key/model ID, and an explicit provider smoke check. Verify any pricing configuration before reporting dollar cost; when rates are unavailable, report token usage and label cost unknown.

## 14. Final demo script and handover

1. Show the demo-data banner and explain which calls use AI and which actions are simulated.
2. Choose the desk-lamp fixture, inspect evidence, and compare compatible versus rejected offers.
3. Show the independently reproducible $8 contribution result and listing draft.
4. Show a pending approval and confirm the supplier order list is empty.
5. Restart the backend/worker, return to the same run, and approve the unchanged proposal.
6. Confirm one simulated supplier order; replay the purchase request and show the same ID.
7. On another fixture run, inject an offer change and demonstrate invalidation/reapproval.
8. Inject a delivery delay, review its evidence and generated customer-response draft.
9. Show evaluation output, including limitations and failures, then describe real integrations as future work.

Handover artifacts: tested source and dependency locks, `.env.example`, seed/scenario fixtures, setup guide, architecture diagram, API documentation, evaluation results/rubric, project report, slide deck, and a clearly labeled backup recording.

The implementation is complete only after a fresh-environment rehearsal passes. A successful generated recommendation alone is not completion of the orchestrator.
