---
status: generated
owner: unknown
---

# Environment variable inventory

Generated; do not edit manually. Refresh from repository root with `python3 scripts/context/refresh-generated-context`.

Source fingerprint: `3e7ed33c623537df5ce2874771451a08ee8adacb7bbd57a593277a2d403fa201`. No application imports, local dotenv values, runtime databases or network calls are used.

Static names and usage sites only. Defaults and operational meaning are in [local development](../runbooks/local-development.md) and [integrations](../architecture/integrations.md). CRA/shell tooling also recognizes PORT, BROWSER and CI; these are not application reads listed below. Dynamic variable names and alternative JS env syntax require generator updates.

| Variable | Source sites |
|---|---|
| `DATABASE_PATH` | [backend/app/main.py](../../backend/app/main.py) |
| `E2E_BASE_URL` | [frontend/playwright.config.js](../../frontend/playwright.config.js) |
| `FRONTEND_ORIGIN` | [backend/.env.example](../../backend/.env.example), [backend/app/main.py](../../backend/app/main.py) |
| `GROQ_API_KEY` | [backend/.env.example](../../backend/.env.example), [backend/app/groq_provider.py](../../backend/app/groq_provider.py) |
| `GROQ_MODEL` | [backend/.env.example](../../backend/.env.example), [backend/app/groq_provider.py](../../backend/app/groq_provider.py), [backend/app/main.py](../../backend/app/main.py) |
| `MODEL_MODE` | [backend/.env.example](../../backend/.env.example), [backend/app/main.py](../../backend/app/main.py) |
| `REACT_APP_API_URL` | [frontend/src/App.js](../../frontend/src/App.js), [frontend/src/CustomerVoice.js](../../frontend/src/CustomerVoice.js), [frontend/src/LaunchPlanner.js](../../frontend/src/LaunchPlanner.js), [frontend/src/MarketResearch.js](../../frontend/src/MarketResearch.js), [frontend/src/PerformanceTracker.js](../../frontend/src/PerformanceTracker.js), [frontend/src/SellingStudio.js](../../frontend/src/SellingStudio.js) |
