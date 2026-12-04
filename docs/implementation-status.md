---
status: historical
owner: unknown
last_verified: 2026-10-15
related_documents:
  - docs/product/requirements.md
  - docs/plans/completed/repository-context-bootstrap.md
---

> Historical implementation chronology, preserved in order. Later entries supersede earlier UI/provider/default-mode claims; old test counts and service-restart notes are not current verification. Use [current requirements](product/requirements.md), [architecture](architecture/overview.md) and the [bootstrap record](plans/completed/repository-context-bootstrap.md). last_verified refers to this classification.

# India-first research update — 10 October 2026

The current priority is product discovery for Indian ecommerce, with Groq replacing Gemini. The home page now centers on an arbitrary niche/product research brief, INR budget, regional audience and English/Hindi/Hinglish output.

Implemented: server-side Groq adapter, bounded JSON repair and validation; Google Trends India RSS ingestion and dated evidence snapshots; persisted research reports; query-specific idea generation; source-ID and budget validation; source-unavailable states; explicit unvalidated-hypothesis and unverified-origin labels; INR catalogue and simulated sourcing costs. Historical USD records retain their currency.

Live mode is the default and requires GROQ_API_KEY in backend/.env. No key was available during implementation, so live model responses have not been verified. Provider tests use mocked HTTP responses. Sample mode remains explicit and does not claim to personalize discovery results.

The India RSS feed was reachable during implementation. It measures general search attention, often news-related, not product demand. Generated product ideas require independent validation. Manufacturing origin and supplier prices are not verified.

---

# Implementation status — 10 October 2026

The first functional college-demo slice is implemented. This document distinguishes shipped behavior from the larger plan.

| Area | Implemented | Remaining |
|---|---|---|
| Home and workspace | Responsive home, catalogue, workflow details, approvals, orders, guide | Additional dashboard visualizations |
| Research | LangGraph pipeline, deterministic demo research, optional structured Gemini research | Live inference validation with credentials, separate sourcing/exception LLM roles |
| Catalogue | 12 products, 36 generated offers, field-level synthetic evidence | External research connectors |
| Money and policy | Decimal arithmetic, exact-variant eligibility, cost and margin floors | Multiple currencies and quantity selection |
| Persistence | SQLite queue/run records, approvals, atomic orders, timeline | Separate job service, database migrations, graph checkpoints |
| Approval | Version/hash matching, expiry, duplicate decision handling | Rich proposal editing |
| Fulfillment | Atomic simulated purchase, unique order per run | Independent mock supplier ledger and external timeout reconciliation |
| Exceptions | Stockout/repricing replans, delivery delays, unsent drafts, resolution | Refund/replacement tools |
| Verification | Backend invariants and browser walkthrough | Full 30-scenario evaluation and academic baseline report |

The default mode is explicitly labeled deterministic demo mode. Live mode affects research and listing generation only. All supplier and delivery data remains simulated. No model performance or business uplift is claimed.

## Architecture of this slice

React → FastAPI → SQLite durable queued run → single in-process worker → LangGraph research/sourcing/proposal pipeline → saved approval → transactional mock order.

The database is the source of truth for approval and order state. The worker never performs a real commerce side effect. If research is interrupted, startup queues it again from saved inputs. An approval survives restart; a repeated approved request returns the saved result.

## Next recommended milestones

1. Introduce an independent supplier simulator with persistent merchant references and accept-then-timeout failure injection.
2. Move work into a separate leased job worker and adopt database-backed graph checkpoints.
3. Add schema migrations and bounded artifact reuse during graph replay.
4. Create the full versioned scenario suite and baseline evaluation report.
5. Validate the live model adapter using an authorized key before extending agent responsibilities.

## Selling Studio replacement

The frontend now centers on Discover, Research and Selling Studio. Catalogue, activity, supplier approvals and order previews have been removed from the interface; existing database records and legacy API endpoints remain compatible.

Implemented:
- Research idea → campaign brief with audience and language carried forward. Suggested pricing and unverified claims are not treated as confirmed facts.
- Groq-backed ad drafts for Instagram, Facebook and YouTube Shorts: hooks, headlines, copy, calls to action, creative direction and scripts.
- English, Hindi and Hinglish briefs; user-supplied confirmed product facts.
- Deterministic contribution and break-even acquisition cost, with a nonpositive-margin warning and total daily budget context.
- Three-stage growth plans with actions and advance/pause criteria, plus prelaunch checks.
- Persistent queued campaigns, polling, startup recovery, retries, idempotency, copy and JSON export.
- Minimal responsive interface, saved campaign history and refreshed guide.

Validation: 46 backend tests passed; production frontend build passed; three Playwright scenarios passed (research, provider-error presentation, campaign creation/persistence and mobile layout). Browser generation used explicit sample mode; live campaign provider integration was tested with a mock, not a paid inference request. Generated claims still require review; no ads are published and no money is spent by this feature.

Suggested next feature (not implemented): Creative Performance Tracker. Capture spend, clicks, delivered orders and returns per creative, compare acquisition cost against contribution, and identify variants to revise, pause or test further.

## Research selection and Performance Tracker

Research cards now explicitly offer “Select product → Selling studio”. The destination restores product, audience and language from the saved report, including after refresh. Facts and price remain user-confirmed inputs.

Added a Performance navigation tab with persisted manual creative measurements. Each dated snapshot records platform, spend, clicks, delivered orders, refunded orders, net price, retained-order cost and total return losses. Calculations include retained orders, acquisition cost, break-even acquisition cost, return-adjusted ROAS, cost per click and contribution after advertising. Undefined ratios display a dash. Results are independent snapshots and are not summed across overlapping periods. This feature does not connect to advertising accounts or change budgets.

Backend validation covers reversed dates, returns exceeding orders, negative amounts, integer counts, zero denominators, idempotency and persistence. 53 backend tests pass. Browser tests cover the product handoff, reload, campaign generation, saved performance results and mobile overflow.

## Distinct workspace tools: Launch Planner

Replaced the visible Performance tab with Launch Planner. Prior measurement records and API remain available for compatibility. The new feature is an operational checklist, independent of ad copy and campaign economics: set a product and launch date, receive nine relative deadlines across sourcing/storefront/fulfilment/launch, save task statuses and notes, filter blockers and completed tasks, and view completion progress. Dates are suggested planning dates; completion is not a guarantee of launch readiness. The planner uses a deterministic checklist and does not require model access.

Overview now contains entry points to the three tools instead of repeating the Research form. Research → Selling Studio selection remains intact. Existing #performance bookmarks resolve to the planner.

Validation: 54 backend tests passed and frontend production build passed. Added browser coverage for launch creation, blocker notes, persistence, task completion/filtering and mobile layout.

## Customer Voice

Implemented a separate Customer Voice tab and Overview entry, plus a product-prefilled link from each research idea. Accepts pasted reviews (one per line) or CSV with a `review` column, including quoted multiline cells. Limits: 3–100 unique reviews, 2,000 characters per review, 60,000-character payload. Exact duplicates are removed; other CSV columns are not sent to the model.

Groq produces categorized findings and proposed supplier checks in English, Hindi or Hinglish. Review IDs are validated against the actual uploaded records; unique supporting-review counts are computed by the server. The interface displays full original evidence, sample-size caveats, category filters, saved analyses, queued progress and retry controls. Invalid references fail analysis. Theme accuracy and authenticity still require human review; citation validation does not establish semantic correctness.

Supplier checks can be added to a selected launch plan with source report/review IDs retained and duplicate additions prevented. Added tasks default to the target launch date and remain pending for review. No external scraping, messaging or publication is performed.

Validation: 58 backend tests, five Playwright tests and production build passed. Browser coverage includes CSV import, evidence display, saved analysis reload, mobile width and launch handoff. Provider validation was mocked; live paid inference was not tested this turn. Backend restarted on port 8000.

## Bauhaus interface redesign

Replaced the quiet sage visual theme with an application-wide Bauhaus design in `frontend/src/bauhaus.css`: warm paper surfaces, black grid lines, geometric display typography, primary red/blue/yellow accents, square controls and strong focus states. Overview now includes original code-native geometric artwork, a research call to action and a numbered tool grid. Updated the brand mark, navigation, form styling, reports, campaign economics, task statuses and review evidence treatments across every page. Mobile layouts retain bottom navigation and stack complex forms; reduced-motion preferences are respected.

All six routes were checked at desktop and 390px mobile widths with no horizontal overflow or browser runtime errors. Production build passed. Existing backend behaviour and stored user data are unchanged.

## Public landing page

Added a separate Bauhaus landing page at `/` and `#landing`, with a geometric hero, feature toolkit, process section, evidence/control explanation, workspace call to action and footer. The workspace Overview remains at `#home`; the workspace brand returns to the landing page. Section links use `#landing/tools` and `#landing/process`. Updated page title, description and browser theme colour.

Validation: production build passed; browser navigation from landing to sections, workspace, back home and research passed. Responsive checks at 390, 768 and 1440px found no horizontal overflow. Restarted the frontend on port 3000 because it was not running.
