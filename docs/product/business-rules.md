---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
  - frontend/src
---

# Business rules

| Rule and scope | Enforcement / evidence | Exceptions and gaps |
|---|---|---|
| Ideas are hypotheses; origin and demand require independent validation | [discovery](../../backend/app/discovery.py) instruction, evidence/origin labels; research tests validate known IDs and price cap | Citation membership does not prove relevance or truth; sample output is not personalized |
| New commerce context is India/INR; historical currency must not be silently converted | main lifespan rejects unfinished non-india-v2 runs; [research tests](../../backend/tests/test_research.py) cover legacy requeue | Historical rows remain readable; no currency conversion |
| Only confirmed input facts may support campaign claims | [selling](../../backend/app/selling.py) prompt and UI facts field | Prompt-level constraint, not semantic proof; operator review required |
| Daily campaign budget is a total across channels | Campaign prompt and economics output | No budget enforcement or actual spend exists |
| Contribution is revenue minus represented variable costs; it is not operating profit | [domain.margin](../../backend/app/domain.py), selling.economics; [performance](../../backend/app/performance.py) includes returns | Fixed costs and omitted tax/cost inputs are excluded. Legacy money uses HALF_UP; performance uses Decimal context rounding, a known inconsistency |
| Unknown legacy supplier cost disqualifies an offer; cheaper wrong variants are ineligible | engine.source and domain.margin; [workflow tests](../../backend/tests/test_workflows.py) | Offers and compatibility flags are synthetic, not independently validated |
| Simulated purchases require current eligible version/hash approval; one order per run | main.decide, 900-second engine proposal, unique orders.run_id | No authentication; “approval” is a local workflow step, not user identity verification. Quantity fixed to one |
| Same creation key/body returns existing record; changed body conflicts | requests table and creation routes; tests for each feature | Legacy run keys are unprefixed while other domains prefix keys. Retries and task updates do not use request keys |
| Customer Voice counts unique cited submitted reviews | [voice.parse/analyse](../../backend/app/voice.py), [voice tests](../../backend/tests/test_voice.py) | 3–100 unique trimmed reviews, 2,000 characters each, 60,000 input characters; CSV `review` header case-sensitive. Authenticity/meaning unverified |
| Repeat voice-to-launch handoff cannot duplicate the same report/finding task | deterministic task ID in voice.add; queue/handoff test | Identical text from a different report can create another task |
| Launch tasks track explicit todo/blocked/done status | [launch models](../../backend/app/launch.py), UI and tests | No automatic task completion or external operational checks |
| Performance snapshots remain independent | calculations use one Measurement; retained orders = orders − returns; [tests](../../backend/tests/test_performance.py) | No period aggregation/attribution; zero denominators produce null |

Do not change these contracts merely to align with historical roadmap text. Record proposed changes and relevant acceptance tests in an active execution plan.
