---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - backend/app
---

# Domain boundaries

| Domain | Responsibility and owned records | Public interface / dependencies / invariant |
|---|---|---|
| Discovery | Niche hypotheses; reports | `/research`, `/trends`; discovery → Groq/trends/catalog, current max_price and source-ID checks |
| Selling | Platform drafts, three-stage plan, economics; campaigns | `/campaigns`; selling → Groq; requested platform set must match output |
| Customer Voice | Parse reviews, classify findings, proposed supplier checks; voices | `/voice`; voice → Groq/store, directly edits launches; evidence IDs/counts valid |
| Launch planning | Nine suggested deadlines, task progress; launches | `/launches`; launch schema/template plus main routes; statuses constrained, notes bounded |
| Performance (compatibility) | Independent manual measurement snapshots; measurements | `/performance`; performance uses Decimal/date validation; no attribution/aggregation |
| Catalogue simulation (compatibility) | Synthetic products/offers, versioned proposals, simulated orders; runs/orders | `/catalog/products`, `/runs`, `/orders`; Engine → LangGraph/domain/catalog/Groq; one order per run after eligible approval |
| Storage/coordinator | Transactional documents, request/scenario dedup, startup recovery; requests/events | Store and create_app; dynamic SQL table identifiers must stay internal, one worker/process |
| Provider/signals | Validated inference and cached public source | groq_provider/trends → httpx; sanitized failures, bounded schema repair, no invented fallback signals |

[Repository map](repository-map.md) links directories; [generated imports](../generated/dependency-graph.md) shows actual module dependencies. These are observed boundaries, not independently deployed services. Known coupling: most API/lifecycle logic is concentrated in main.py; voice owns both transport and persistence and reaches across into launch records. Frontend request helpers repeat across features. Changes should preserve contracts without starting an unsolicited framework refactor.
