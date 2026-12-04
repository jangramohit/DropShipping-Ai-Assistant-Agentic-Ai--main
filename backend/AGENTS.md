# Backend scope

- Entry: [main.py](main.py) re-exports [app/main.py](app/main.py); `create_app` wires storage, worker, routers and lifespan. Importing that module initializes the module-level app/database.
- Use explicit temporary `DATABASE_PATH`, `MODEL_MODE=demo`, and an empty `GROQ_API_KEY` for isolated validation; fixtures also pass temporary paths and `worker=False`.
- [Store](app/store.py) owns SQLite transactions. Keep table names internal constants, never request input. Do not hold transactions across provider calls. Orders and approval state share one transaction.
- [Voice](app/voice.py) owns its APIRouter; most other routes are nested in create_app. The LangGraph engine serves legacy runs, not the discovery/campaign/voice queues.
- Preserve Decimal policy checks, bounded output repair, citation validation and version/hash approval checks. Add meaningful regression coverage for changes to these behaviors.
- From this directory: `DATABASE_PATH=/tmp/dropflow-context-import.db MODEL_MODE=demo GROQ_API_KEY= venv/bin/python -m pytest -q`. Prefer a unique temporary directory for concurrent runs; see [testing](../docs/engineering/testing.md).
- Update [generated context](../docs/generated/README.md) for routes/storage/config/import changes and [data flow](../docs/architecture/data-flow.md) for lifecycle changes.
