---
status: historical
owner: unknown
last_verified: 2026-10-15
related_documents:
  - docs/product/vision.md
  - docs/plans/backlog.md
---

> Historical research and proposed roadmap. Repository descriptions and external vendor claims reflect the original research date and were not revalidated as current guidance. Use [current vision](product/vision.md) and [unselected backlog](plans/backlog.md). Original rationale is retained below; last_verified refers to this classification only.

# Agentic Dropshipping Orchestrator — Feature Research and Delivery Roadmap

Research date: 10 October 2026. Based on inspection of this repository and primary vendor documentation. API capabilities are documented, not authenticated or integration-tested in this research. Estimates and product recommendations below are engineering judgments, not vendor guarantees or measured business outcomes.

For the detailed college-demo build sequence, database design, API contracts, recovery behavior, and verification gates, see the [implementation plan](implementation-plan.md).

## 1. Recommended product direction

Build an operations workspace that takes a merchant from a product idea to an approved listing, then coordinates sourcing, fulfillment, delivery exceptions, and contribution-margin monitoring. Its core promise should be: **Every recommendation has evidence; every consequential action has a policy; every workflow has a recoverable history.**

Confirmed priority: **college/demo project first**. Build a local, single-user demonstrator using real model inference and clearly labeled synthetic product, supplier, order, and tracking data. Use one target country and currency. Real Shopify access, supplier purchases, advertising, and customer messages are future extensions, not requirements for the assessed demo. The commercial research below remains a reference for future work; the demo scope and sequence in section 1A take precedence over its P0/P1 labels and production estimates.

The strongest initial feature combination is supplier comparison + margin calculation + order exception management + an approval inbox. It connects decisions that otherwise live in separate screens. Product copy generation is useful but should support this workflow rather than define the product.

## 1A. College/demo project specification — primary roadmap

Suggested title: **DropFlow: An Explainable Agentic AI Orchestrator for Dropshipping Workflows**.

Project objective: demonstrate how an orchestrated AI system gathers evidence, compares alternatives, uses deterministic tools, pauses for approval, and replans after a simulated disruption. Evaluate correctness, traceability, and recovery rather than claiming real-world profitability or market demand prediction.

### Scope and feature choices

| Build order | Demo feature | Implementation boundary | What it demonstrates |
|---|---|---|---|
| 1 | Product research dossier | Retrieve from a supplied catalogue and reference documents; show source IDs and dates | Grounded generation and missing-information handling |
| 2 | Supplier comparison | Three synthetic offers per product, including incompatible variants | Structured reasoning and constraint checking |
| 3 | Margin tool | Decimal arithmetic, configurable freight/fees/loss reserve | Reliable tool use instead of LLM arithmetic |
| 4 | Orchestrator and run timeline | Typed state, bounded retries, persistent checkpoints | Stateful coordination and recoverability |
| 5 | Approval inbox | Approve/reject an exact proposed action version | Human-in-the-loop control |
| 6 | Mock order execution | Local adapter issues simulated order IDs and records actions | Tool execution and duplicate prevention |
| 7 | Exception simulation | Buttons inject stockout, quote change, delay, and timeout | Adaptation and failure recovery |
| 8 | Listing/support drafts | Generate from verified catalogue fields and order state | Useful outputs from shared context |

Implement three bounded reasoning roles: Research Analyst, Sourcing Planner, and Exception Resolver. Coordinate them through one workflow. The margin calculator, policy checker, and mock order adapter are deterministic tools, not additional AI agents. All roles can use the same configurable model; multiple model providers are unnecessary.

Each role returns a validated schema: findings, evidence IDs, missing fields, recommended action, and a concise decision rationale. Display observable tool inputs/outputs and decisions in the timeline; do not depend on exposing private model reasoning. A malformed output gets a bounded repair attempt, then an explicit failure state.

### Demonstration flow, approximately 7–10 minutes

1. Enter a product and constraints: target country, maximum landed cost, and minimum contribution margin.
2. Generate a dossier from the demo catalogue with visible evidence references.
3. Compare three offers: one cheaper but incompatible, one suitable, and one expensive. Reject incompatible offers through rules.
4. Calculate margin and generate a listing draft from the chosen variant's verified facts.
5. Pause at approval. Show that no simulated order exists before approval; approve and create exactly one order.
6. On a second run, inject a stockout before approval. The system proposes another compatible offer and recalculates margin; if none qualifies, it requests manual review.
7. Inject a delivery delay on the first order. Create one exception case and draft a response using known tracking information.
8. Replay a duplicate event and restart a paused run to demonstrate duplicate prevention and persistence.

Always display a “Demo data / simulated commerce actions” indicator. A prerecorded model response may be a presentation fallback, but label it as replayed rather than live inference.

### Minimal technical design

Keep React and FastAPI. Use LangGraph with a local persistent checkpointer and SQLite for domain state/action history. Use a single local worker or resumable run loop; Redis, microservices, and a managed database are unnecessary for this scope. Persist each run ID, status, input, output, approval, and mock action before acknowledging completion. Reconcile incomplete runs at startup.

Build connector interfaces with a mock implementation now so that later Shopify/supplier adapters can reuse the workflow. Use structured catalogue queries and simple document retrieval first; add embeddings only if a larger document set demonstrates a need.

Suggested screens: Research & Offers, Workflow Timeline, Approval Inbox, and Orders & Exceptions. Include a small evaluation-results panel or exported report. Public deployment would require authentication and additional hardening; the initial deliverable is a local single-user demo.

### Dataset and evaluation plan

Create a versioned synthetic dataset of 12 products with three supplier offers each. Include variant attributes, stock, destination, freight, processing time, and reference facts. Construct 30 scenario fixtures: five each for normal execution, incompatible/unavailable offers, missing costs, changed quotes, duplicate/ambiguous execution, and delivery exceptions. Record expected invariants independently of the agent's chosen wording.

Compare the existing single-prompt analyzer, a deterministic rules-only workflow, and the proposed agentic workflow on the tasks each can attempt. Mark unsupported execution tasks as unsupported, rather than scoring the original analyzer as if it were designed to fulfill orders. Evaluate model-generated recommendations across multiple runs and report variability.

| Metric | Measurement |
|---|---|
| Task completion | Completed eligible scenarios / eligible scenarios, including correct escalation |
| Constraint satisfaction | Recommendations respecting variant, stock, cost, and approval rules |
| Numeric correctness | Margin results compared with independently calculated fixtures |
| Grounding | Supported factual claims / reviewed factual claims; valid evidence references |
| Recovery | Restart and duplicate scenarios that preserve the intended state and action count |
| Efficiency | Per-run latency, model calls, tokens, and estimated inference cost |
| Usability | Small peer review of task clarity and approval comprehension, reported with sample size |

Release conditions for the demo: all money fixtures pass, no unapproved mock purchase, no duplicate purchase in the tested replay scenarios, and no silent use of missing cost data. Report observed quality results rather than inventing accuracy or savings percentages. Synthetic tests demonstrate behavior under controlled conditions, not production reliability.

### Student delivery schedule and deliverables

Plan **4–6 weeks for a small student team working part-time**; this is a scope estimate that depends on experience and available hours. A practiced full-time developer may build a narrower version in 3–4 weeks.

| Week | Deliverable |
|---|---|
| 1 | Clean configuration, dataset, schemas, deterministic margin tool, basic research UI |
| 2 | Grounded research and supplier roles, mock connectors, offer comparison |
| 3 | Stateful workflow, action ledger, approval screen, simulated order execution |
| 4 | Exception scenarios, restart/replay checks, full demo walkthrough |
| 5 | Baseline comparisons, repeated evaluations, measured results and error analysis |
| 6 | Buffer, documentation, presentation, recorded backup demo and final polish |

Submission package: source code, reproducible setup instructions, synthetic dataset, architecture/workflow diagram, evaluation fixtures and results, project report, presentation, and a short demo recording. State the academic contribution as integration and experimental evaluation of grounded reasoning, deterministic tools, approvals, and recovery—not invention of a new learning algorithm.

Run locally on existing hardware and set a small model-usage cap, for example $10–20 for development and evaluation. This is a chosen budget limit, not a price quote or guarantee that all planned runs fit. Measure a few runs before scaling evaluation; no paid commerce integrations are required.

## 2. What the repository actually contains

| Area | Observed implementation | Implication |
|---|---|---|
| `backend/main.py` | FastAPI health route and `/analyze-product`; a prompt asks Gemini for three pros, three cons, and a verdict based on general knowledge | A useful prototype, but no evidence retrieval or real commerce actions |
| `frontend/src/App.js` | Product-name input, fetch call, loading/error handling, and text result | Can evolve into the research screen; no operations workspace yet |
| Model configuration | Hardcoded credential and `gemini-1.5-flash` identifier; startup prints success without a model request | Rotate the exposed credential, use environment configuration, and validate an available model with an actual smoke test |
| Dependencies | Python dependencies are unpinned | Establish reproducible versions and a lock strategy before integration work |
| README | Advertises copywriting, personas, ads, and a search-enabled chatbot | These capabilities are not implemented in the inspected application files |
| `1.py` (historical; removed 2026-12-04) | GitHub contribution-activity helper | Unrelated to the application runtime; see the current [repository map](architecture/repository-map.md) |
| Application foundations | No database, authentication, job queue, approval flow, commerce connector, or application tests found in the inspected source | These are prerequisites, not optional finishing work |

Keep FastAPI and React. Introduce modules incrementally; a framework rewrite is not required to validate the product. Keep model IDs configurable and review availability against Google's [model lifecycle documentation](https://ai.google.dev/gemini-api/docs/deprecations).

## 3. Market evidence and differentiation

AutoDS already advertises product importing, stock/price monitoring, order automation, tracking updates, and AI content tools. DSers lists supplier comparison/mapping, stock and pricing management, bulk ordering, and tracking. This makes generic automation and AI descriptions baseline functionality. These are vendor claims, not independently tested comparisons. [AutoDS features](https://www.autods.com/shopify/features/), [DSers features](https://www.dsers.com/en/features).

Proposed differentiation is a hypothesis to validate with merchants, not a claim that competitors lack these capabilities:

| Proposed advantage | Concrete merchant experience | Validation method |
|---|---|---|
| Evidence attached to decisions | Open a recommendation and see its quotes, timestamps, missing facts, and calculations | Ask merchants to compare it against their current sourcing process |
| Margin-aware operations | A freight increase triggers a recalculation and actionable choices | Replay historical price changes and inspect suggested responses |
| Exception-centered workspace | Delayed, unmapped, unprofitable, and ambiguous orders appear in one queue | Measure time to resolve each case before and during a pilot |
| Explainable supplier substitution | Compare exact variants, delivery expectations, and cost before switching | Have an operator audit every proposed match |
| Replay before automation | Show what a new policy would have done to past orders | Compare actions against historical outcomes and operator judgment |

## 4. Prioritized feature portfolio

P0 = first operational pilot; P1 = next expansion; P2 = defer until access or data is available. High feasibility means a clear implementation route; it does not mean access has already been granted. Effort is incremental engineer-weeks after shared foundations, excluding approval delays; rows overlap and should not be summed into a schedule.

| Feature | Priority | Feasibility | Effort | Key dependency |
|---|---|---|---|---|
| Evidence-backed product research | P0, narrow scope | High with imports; medium with live trend feeds | 1–2 | Product facts and attributable sources |
| Landed-cost and margin engine | P0 | High | 1–2 | Cost, freight, fees, currency, loss assumptions |
| Supplier and exact-variant comparison | P0 | Medium | 2–3 | Supplier access and SKU mapping |
| Listing/SEO/creative draft studio | P0, small scope | High | 1–2 | Verified product facts and store access |
| Approval inbox and action history | P0 | High | 1–2 | Authentication, policy rules, persistent runs |
| Paid-order orchestration | P0 | Medium | 3–4 | Store webhooks, supplier order lifecycle |
| Stock and cost change monitor | P0 | High within one connector | 1–2 | Freshness policy and rate-aware polling |
| Delivery exception agent | P0, basic alerts | High with tracking access | 1–2 | Supplier or tracking events |
| Customer support copilot | P1 | High for drafts | 1–2 | Authorized order data and store policies |
| Returns and refund coordinator | P1 | Medium | 2–3 | Return rules, supplier eligibility, refund integration |
| Supplier outcome scorecards | P1 | High descriptively | 1–2 | Actual delivery, defect, and refund records |
| Operational profit dashboard | P0, limited scope | High with explicit estimates | 1–2 | Order cost ledger and spend imports |
| Shadow mode and policy replay | P0 basic; P1 advanced | High with event history | 1–2 | Versioned inputs, policies, and actions |
| Marketing experiment planner | P1 | High for planning; medium for writes | 2–3 | Ad reporting access and attribution rules |
| Demand/cash requirement scenarios | P2 | Medium | 2–4 | Sufficient history and validated assumptions |
| India COD/NDR/RTO operations | Conditional P1 | Medium | 2–4 | Domestic supplier and logistics access |

## 5. Detailed feature specifications

### A. Evidence-backed product research

Replace the generic verdict with a dossier: product specifications, target market, supplier candidates, sample competing offers, cost scenarios, risks, source dates, and unresolved questions. Separate sourced facts from assumptions and AI interpretations.

The agent selects relevant sources, extracts structured observations, identifies contradictions, and proposes a small test. Ranking uses merchant-configured criteria such as margin, delivery time, differentiation, and evidence completeness. Any numeric score must disclose weights; it is not a calibrated probability of success.

Start with supplier data, merchant uploads, and a small set of permitted research sources. Google's official Trends API page still describes a limited alpha, so do not make its availability an MVP prerequisite. Search interest is a research signal, not a sales forecast. [Google Trends API](https://developers.google.com/search/apis/trends).

Acceptance: each material factual claim has a source/reference and observation date; missing freight or supplier identity prevents a “ready to launch” status. Measure research time and citation accuracy, not claimed “winning product” accuracy.

### B. Landed-cost and margin engine

Use deterministic decimal arithmetic for money; use AI to explain results and ask for missing inputs. Store an estimate separately from settled order costs.

```text
Contribution before advertising =
  merchandise revenue after discounts, excluding collected tax
  + shipping revenue retained
  - supplier item cost
  - fulfillment and shipping cost
  - seller-borne duties/nonrecoverable taxes
  - payment and variable platform fees
  - expected refund/return/chargeback loss

Contribution after advertising = contribution before advertising - allocated ad cost
Break-even acquisition cost = contribution before advertising
```

Avoid subtracting refunds twice: realized ledgers reverse revenue and record actual costs, replacing the estimate. Advertising allocation is an estimate when attribution is incomplete. Fixed overhead belongs in a separate operating-profit calculation.

Illustration, not a vendor quote: $40 merchandise revenue + $0 shipping collected − $12 product − $6 shipping − $2 fees − $2 expected loss = $18 before advertising. At $10 acquisition cost, contribution is $8. At $9 shipping cost, it falls to $5. Simplified break-even ROAS is $40/$18 ≈ 2.22 when ad reporting uses that same $40 revenue definition; this is not a universal threshold.

Show optimistic/base/stress scenarios and input freshness. Acceptance: reconciled fixtures produce exact totals; unknown costs remain visibly unknown and block automatic purchasing if required by policy.

### C. Supplier comparison and resilient sourcing

Compare offers by exact variant, destination, warehouse, quantity, shipping service, landed cost, and observed fulfillment history. CJ documents product, stock, freight, order, payment, and tracking interfaces, making it a reasonable first connector candidate subject to account validation. [CJ API catalogue](https://developers.cjdropshipping.com/en/api/api2/).

The AI proposes candidate matches and summarizes tradeoffs. Deterministic checks enforce variant identity, stock freshness, destination eligibility, and cost limits. Require an approved mapping before automatic substitution: visually similar products can have different sizes, materials, plugs, or package contents.

Cold start: display supplier claims and missing outcome data. Later show delivery-time distributions, cancellation rates, and return reasons with sample counts; do not treat three successful deliveries as reliable evidence of long-term quality.

Acceptance: no incompatible variant can be silently substituted. Measure mapping accuracy, quote-to-invoice drift, and supplier-caused cancellation rate.

### D. Listing and creative draft studio

Generate titles, descriptions, FAQ drafts, metadata, image alt text, ad hooks, and localization from the approved product dossier. Link each factual claim to a verified field. Use merchant-owned or authorized assets and preserve accurate product appearance.

Start with an editable draft and store preview. Do not invent reviews, certifications, delivery guarantees, or efficacy claims. Publication becomes a separate approved action. Shopify's GraphQL Admin API supports store data operations and is the recommended direction for new integrations. [Shopify APIs](https://shopify.dev/docs/apps/build/apis).

Acceptance: variants and factual fields survive publishing round trips; unsupported claims are flagged. Measure edit time and acceptance rate. Any conversion improvement needs an actual experiment.

### E. Approval inbox and policy controls

Every proposed action should include the target, before/after values, evidence, money impact, reason, expiry, and allowed next steps. Provide approve, reject, edit, and request-more-evidence controls. Approval is bound to a specific action version; changed prices invalidate stale approvals.

Suggested initial authority:

| Operation | Pilot behavior |
|---|---|
| Read catalogue, calculate margin, summarize evidence | Automatic within authorized store access |
| Generate listing or support drafts | Automatic draft |
| Publish listing or change price | Merchant approval |
| Purchase supplier order, issue refund, change ad budget | Merchant approval |
| Send customer message | Approval initially; later approved templates and explicit policies |
| Substitute supplier or product | Approval with compatibility evidence |

These are product design defaults; merchants can later authorize bounded automation. Keep a per-action and daily spend cap, action allowlist, expiry rules, and a global pause. The LLM cannot change its own limits.

Acceptance: all write actions are tied to authorization and a durable audit record, including denied attempts. Report approval queue age and approval-to-execution drift.

### F. Paid-order orchestration

Suggested lifecycle:

```text
RECEIVED → VALIDATED → QUOTED → AWAITING_APPROVAL
→ SUBMITTING → SUPPLIER_CONFIRMED → SHIPPED → DELIVERED

Exception states: BLOCKED, UNKNOWN_EXTERNAL_RESULT, CANCELED, MANUAL_REVIEW
```

On a paid-order event, validate status and SKU mappings, fetch a fresh quote, calculate margin, check policies, then prepare the supplier order. After authorization, execute through typed tools and record external identifiers. Separate supplier order creation from payment and fulfillment confirmation according to the connector's actual lifecycle. CJ documents multiple order processing paths; the selected path must be validated end to end. [CJ order synchronization](https://developers.cjdropshipping.com/en/api/start/Orders-Synchronization-Processing.html).

Deduplicate incoming deliveries and enforce a business-level uniqueness key for each intended purchase. Shopify documents webhook verification and duplicate handling. [Shopify webhook verification](https://shopify.dev/docs/apps/build/webhooks/verify-deliveries).

Critical failure behavior: if a supplier call times out after possible acceptance, enter `UNKNOWN_EXTERNAL_RESULT`, query for the external order using a merchant reference where supported, and reconcile before retrying. If that cannot establish the result, escalate. A graph checkpoint alone cannot guarantee exactly-once effects across external services.

Acceptance: duplicate/reordered events, worker restarts, ambiguous timeouts, canceled orders, and price changes cannot create an unchecked second purchase. Measure touchless completion alongside error rate and manual recovery time.

### G. Stock, price, and delivery exception monitoring

Detect supplier stockouts, cost increases, missing tracking, failed delivery attempts, and overdue shipments. The agent gathers context and proposes alternatives; code checks policy and data freshness.

Start with alerts and draft responses. Later allow explicitly authorized actions such as temporarily disabling an affected variant. A supplier stock snapshot is not a reservation; recheck before committing an order. Adapt polling to supplier limits and catalogue importance. Shopify uses API limits that the connector must respect. [Shopify API limits](https://shopify.dev/docs/api/usage/limits).

Supplier tracking may suffice initially. AfterShip documents tracking and delivery-exception events as an optional broader integration. [AfterShip webhook specifications](https://www.aftership.com/docs/tracking/webhook/webhook-specifications).

Acceptance: one active case per underlying exception, with relevant event history and ownership. Measure detection latency, false alerts, and time to resolution.

### H. Support, returns, and outcome learning

Ground support drafts in order status and the store's approved policies. The copilot proposes a response and cites its internal evidence. Escalate uncertain delivery promises, damaged-item disputes, and requests outside policy.

Returns workflows gather reason/evidence, determine eligibility, calculate refund/replacement economics, and prepare the next action. Do not assume a supplier accepts returns because the storefront does. Return authorization, payment refund, and supplier reimbursement are separate states.

Aggregate outcomes into SKU and supplier scorecards. The feedback should change recommendations only through versioned rules or evaluated model updates; avoid unconstrained “self-learning.” Acceptance: no cross-customer data exposure and no unapproved refund. Measure operator corrections, response time, and repeat contacts.

### I. Replay and shadow mode

Run proposed policies against historical events without external writes. Show orders that would have been blocked, purchases proposed, estimated margin changes, and required approvals. Label counterfactual savings as estimates: historical data cannot prove that a different supplier would have delivered successfully.

This is both a product feature and the safest path toward more autonomy. Begin with replayable fixtures, then read-only live observation, then approved writes, then narrowly bounded automation.

Acceptance: the same versioned inputs and rules reproduce deterministic decisions; model-generated suggestions retain their original output and configuration for review.

### J. Marketing and demand intelligence

First build campaign briefs, creative hypotheses, experiment plans, and reporting imports. Tie evaluation to contribution after returns and acquisition cost, not just clicks or reported revenue. Keep minimum sample and observation-period settings explicit, and display attribution limitations.

Direct ad operations are a later connector: Google Ads requires a developer token and access levels determine permitted use. Do not assume an account can immediately perform production writes. [Google Ads access levels](https://developers.google.com/google-ads/api/docs/api-policy/access-levels).

Demand forecasts should initially be simple baselines and scenarios, with prediction intervals and backtesting. New products have insufficient history for reliable custom forecasts. A research agent may propose tests; it cannot guarantee viral products or profitable ads.

### K. Optional India-first workflow

For domestic suppliers, add cash-on-delivery confirmation, address correction, serviceability checks, non-delivery report (NDR) follow-up, and return-to-origin (RTO) cost reporting. Shiprocket documents shipment, tracking, and NDR interfaces; exact account capabilities need validation. It is a logistics connector, not a substitute for a supplier sourcing integration. [Shiprocket API](https://apidocs.shiprocket.in/).

Begin with transparent rules and human review rather than a customer-risk model without labeled outcomes. Track delivery/RTO rates by operational conditions with sample sizes. Outbound messages require the chosen channel integration and merchant-approved communication rules. Keep country-specific tax/duty inputs configurable and sourced rather than inferred by the language model.

## 6. Future connected-pilot architecture

This architecture describes the production expansion. Use the smaller local design in section 1A for the college deliverable.

```text
React workspace
    │ authenticated commands / status updates
FastAPI API and authorization
    │
PostgreSQL: business state, evidence, action ledger, approvals, inbox/outbox
    │                              │
Background worker                 Webhook ingestion + scheduled reconciliation
    │
LangGraph workflow with persistent checkpoints
    │
Research / Sourcing / Content / Exception reasoning nodes
    │ typed proposals
Deterministic validation + policy enforcement
    │ authorized actions only
Connector adapters: Shopify / supplier / tracking / optional ads
```

Use one orchestrator and a few specialized reasoning nodes. Separate agents should exist where tasks need distinct context or tools; routine arithmetic, API syncing, retries, and state transitions do not need LLM calls.

LangGraph is a practical fit with the existing LangChain usage. Persistent checkpoints support recovery; interrupts support approval pauses. Use database-backed persistence for deployed runs and keep side effects idempotent, including code re-executed when a paused node resumes. [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts).

Suggested components: PostgreSQL, SQLAlchemy/Alembic, Pydantic tool schemas, one worker/queue implementation, object storage for evidence/assets, and structured traces with secret/PII redaction. A vector index is optional for policy-document retrieval; order and inventory truth belongs in structured tables. Add further workflow infrastructure only when measured requirements justify it.

Core entities: Store, UserRole, Product, Variant, SupplierOffer, VariantMapping, Evidence, Quote, Order, Shipment, CostEntry, WorkflowRun, ProposedAction, Approval, ToolAttempt, WebhookDelivery, ExceptionCase, and PolicyVersion. Every tenant-owned record and query must carry an enforced store/tenant boundary.

Tool contracts need validated arguments, tenant context, permission scope, idempotency key, timeout, retry classification, and structured results. Store credentials encrypted outside prompts. Treat supplier text, web pages, and customer messages as untrusted data: they cannot authorize tools or override policies.

Shopify customer/order data access must be scoped to the app's needs and applicable protected-data requirements. Make access validation an early spike, before committing to support workflows. [Shopify protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data).

Proposed module layout:

```text
backend/app/
  api/              # authenticated routes and webhook endpoints
  domain/           # money, order states, policy rules
  workflows/        # graph definitions and typed state
  agents/           # bounded reasoning and response schemas
  connectors/       # Shopify, supplier, tracking, mock adapters
  persistence/      # models, migrations, inbox/outbox, audit
  workers/          # jobs, retries, reconciliation
  evaluations/      # recorded scenarios and quality checks
frontend/src/
  features/         # research, approvals, orders, exceptions, profit
```

## 7. Future connected-pilot delivery plan

The confirmed college/demo schedule is in section 1A. The following plan applies only if the project later progresses to real merchant operations.

Planning estimate: **10–14 weeks for a tightly scoped operational pilot with two experienced engineers**, assuming credentials and review access arrive promptly. This is not the complete feature portfolio or a public multi-tenant SaaS launch. A solo or part-time implementation takes longer. Supplier, ad, and app approval delays can dominate elapsed time.

| Stage | Approximate window | Deliverable and exit gate |
|---|---|---|
| Access and foundations | Weeks 1–2 | Rotate credential; configure/test model; auth, DB and migrations; validate Shopify read access and supplier quote access; explicit mock fallback |
| Research and launch planning | Weeks 3–4 | Evidence dossier, SKU mappings, deterministic margins, listing drafts; sources and money fixtures verified |
| Operational core | Weeks 5–7 | Durable order workflow, action ledger, approval inbox, mock supplier writes; replay/failure tests pass |
| Connected fulfillment | Weeks 8–10 | Controlled supplier execution, stock monitoring, basic tracking exceptions, limited profit view; ambiguous-order reconciliation proven |
| Pilot and hardening | Weeks 11–14 | Read-only observation followed by approved writes; backup/restore, tenant isolation, cost caps, operator runbook and measured outcomes |

For a college/demo version, target roughly 3–4 weeks for one experienced developer using recorded supplier fixtures: research → margin comparison → approval → simulated purchase → delayed-shipment exception → proposed resolution. Label all simulated data and never present it as live fulfillment.

First implementation slice: merchant enters a product, imports two offers, compares calculated margins, selects an exact variant, reviews a listing draft, and approves a simulated order. This proves the workflow before supplier payments or marketing complexity are added.

## 8. Future connected-pilot budget and feasibility gates

These operating allowances and real-account gates do not apply to the initial local college demo; use section 1A's usage cap and synthetic scenarios instead.

Budget ranges here are planning allowances, not researched vendor prices. For a small pilot, reserve approximately $50–200/month for application hosting/database/queue/logging and $20–150/month for text-model/research usage. Actual costs depend on provider, traffic, retention, and model choice. Exclude storefront subscription, supplier purchases, shipping, paid tracking/search plans, customer messaging, image/video generation, advertising, and developer labor.

Calculate inference cost from observed usage:

```text
Monthly model cost = runs × calls per run ×
  [(mean input tokens × input price per million
    + mean output tokens × output price per million) / 1,000,000]
```

For an illustrative workload of 1,000 runs/month, three calls/run, and 2,000 input + 500 output tokens/call, the workload is 6 million input and 1.5 million output tokens before retries. Apply the chosen model's current rates during implementation. Cap calls, retries, tokens, and dollars per run; cache reusable supplier/product facts and avoid invoking the model for unchanged stock records.

Before building deeply, pass these gates:

1. A real store connection returns required product/order fields with authorized scopes.
2. A real supplier connection returns usable variants, destination freight, and stock; confirm purchase/payment/cancellation semantics.
3. Ten representative SKUs can be mapped without ambiguous substitutions.
4. Test orders can be reconciled after timeout without blind repeat submission.
5. Representative order costs can be reconciled or marked explicitly incomplete.

If access fails, retain the same workflow with a manual import/approved export adapter. Do not substitute fragile scraping and call it an equivalent integration.

## 9. Validation and pilot measures

Proposed release gates, not achieved results:

| Area | Required check |
|---|---|
| Money | Exact currency/rounding fixtures; missing-cost behavior; refund reserve replaced without double counting |
| Workflow recovery | Restart during approval and execution; duplicate/out-of-order events; revoked permission; stockout; expired quote |
| External writes | Ambiguous response reconciles or escalates; no blind duplicate purchase; canceled order rechecked before execution |
| Model quality | Human-reviewed factual accuracy, citation validity, valid schemas, unsupported-claim rate |
| Security | Cross-tenant reads/writes rejected; webhook signatures checked; malicious product text cannot trigger a purchase |
| Operations | Backups restore; stalled runs visible; global pause works; connector failure generates an actionable case |

Establish a baseline with merchants, then measure time per researched SKU, intervention rate per order, time to resolve exceptions, cost discrepancy, model cost per workflow, and contribution after advertising and returns. Faster automation is not a success if duplicate orders or refund losses increase. Use a small pilot with several merchants to test usefulness; it cannot establish broad financial performance.

## 10. What to defer

Defer unrestricted autonomous spending, automatic supplier negotiation, broad marketplace scraping, many store platforms at once, AI-generated customer reviews, custom demand-model training without data, and a large collection of agents with overlapping responsibilities. Also defer definitive product-compliance judgments: category requirements need sourced documentation and qualified review when appropriate.

The first product should earn increased autonomy through reliable outcomes. Prioritize accurate costs, recoverable workflows, and fast exception resolution before adding more generated content or additional integrations.
