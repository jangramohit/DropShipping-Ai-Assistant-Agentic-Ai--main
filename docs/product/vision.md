---
status: current
owner: unknown
last_verified: 2026-10-15
applies_to:
  - frontend/src
  - backend/app
---

# Product purpose and boundaries

DropFlow India helps an individual operator explore ecommerce products for Indian buyers, draft marketing content, inspect customer feedback and prepare a launch. The intended users inferred from UI and the retained demo specification are aspiring merchants and college/demo evaluators; no deployed customer population has been verified.

The outcome is a saved, reviewable hypothesis or checklist, not a verified profitable product. The public landing page introduces the workspace; Overview routes to Research, Selling Studio, Customer Voice and Launch Planner. English/Hindi/Hinglish are requested output languages. Monetary inputs are INR for new workflows.

Maturity: implemented local demonstrator with automated backend tests and browser scenarios. There is no authentication, multi-tenant isolation, production deployment manifest or independent durable worker. Live provider operation needs account-level validation. [Requirements](requirements.md) distinguish visible features from retained compatibility APIs.

Current non-goals: real purchases/payments, listing or ad publication, budget changes, customer messages, verified suppliers/origin, measured product demand, automatic scraping of reviews, and claims of production readiness. Historical ambitions remain in the [research roadmap](../dropshipping-orchestrator-research.md); they are not current commitments.
