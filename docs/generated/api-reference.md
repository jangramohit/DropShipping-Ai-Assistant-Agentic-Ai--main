---
status: generated
owner: unknown
---

# API route inventory

Generated; do not edit manually. Refresh from repository root with `python3 scripts/context/refresh-generated-context`.

Source fingerprint: `ae0d781ecc1cfcf31b10b2683175c0238d6fb7d0b5c8b8feb8898c52340f45a9`. No application imports, local dotenv values, runtime databases or network calls are used.

Static inventory of declared handlers, not the complete OpenAPI schema. FastAPI also supplies `/docs`, `/redoc` and `/openapi.json`. Request defaults, validation/errors and lifecycle semantics remain in source and runtime OpenAPI. Parameter names expose schema references, not credentials.

| Method | Path | Success status | Typed parameters | Handler |
|---|---|---|---|---|
| GET | `/` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `health` |
| GET | `/api/v1/campaigns` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `campaigns` |
| POST | `/api/v1/campaigns` | 202 | `payload: selling.CampaignInput, idempotency_key: str` | [backend/app/main.py](../../backend/app/main.py) `create_campaign` |
| GET | `/api/v1/campaigns/{cid}` | 200 | `cid: str` | [backend/app/main.py](../../backend/app/main.py) `campaign_detail` |
| POST | `/api/v1/campaigns/{cid}/retry` | 202 | `cid: str` | [backend/app/main.py](../../backend/app/main.py) `retry_campaign` |
| GET | `/api/v1/catalog/products` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `catalog` |
| GET | `/api/v1/health` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `health` |
| GET | `/api/v1/launches` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `launches` |
| POST | `/api/v1/launches` | 201 | `payload: launch.LaunchInput, idempotency_key: str` | [backend/app/main.py](../../backend/app/main.py) `create_launch` |
| POST | `/api/v1/launches/{lid}/tasks/{tid}` | 200 | `lid: str, tid: str, payload: launch.TaskUpdate` | [backend/app/main.py](../../backend/app/main.py) `update_launch_task` |
| GET | `/api/v1/orders` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `orders` |
| GET | `/api/v1/performance` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `measurements` |
| POST | `/api/v1/performance` | 201 | `payload: performance.Measurement, idempotency_key: str` | [backend/app/main.py](../../backend/app/main.py) `save_measurement` |
| GET | `/api/v1/research` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `research_reports` |
| POST | `/api/v1/research` | 202 | `payload: discovery.DiscoveryInput, idempotency_key: str` | [backend/app/main.py](../../backend/app/main.py) `create_research` |
| GET | `/api/v1/research/{rid}` | 200 | `rid: str` | [backend/app/main.py](../../backend/app/main.py) `research_detail` |
| POST | `/api/v1/research/{rid}/retry` | 202 | `rid: str` | [backend/app/main.py](../../backend/app/main.py) `retry_research` |
| GET | `/api/v1/runs` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `runs` |
| POST | `/api/v1/runs` | 202 | `payload: RunInput, idempotency_key: str` | [backend/app/main.py](../../backend/app/main.py) `create_run` |
| GET | `/api/v1/runs/{rid}` | 200 | `rid: str` | [backend/app/main.py](../../backend/app/main.py) `run_detail` |
| POST | `/api/v1/runs/{rid}/decision` | 200 | `rid: str, payload: Decision` | [backend/app/main.py](../../backend/app/main.py) `decide` |
| POST | `/api/v1/runs/{rid}/retry` | 202 | `rid: str` | [backend/app/main.py](../../backend/app/main.py) `retry` |
| POST | `/api/v1/runs/{rid}/scenario` | 200 | `rid: str, payload: Scenario` | [backend/app/main.py](../../backend/app/main.py) `scenario` |
| GET | `/api/v1/trends` | 200 | `none` | [backend/app/main.py](../../backend/app/main.py) `trend_signals` |
| GET | `/api/v1/voice` | 200 | `none` | [backend/app/voice.py](../../backend/app/voice.py) `listing` |
| POST | `/api/v1/voice` | 202 | `payload: Input, idempotency_key: str` | [backend/app/voice.py](../../backend/app/voice.py) `create` |
| POST | `/api/v1/voice/{vid}/launch-check` | 200 | `vid: str, payload: AddCheck` | [backend/app/voice.py](../../backend/app/voice.py) `add` |
| POST | `/api/v1/voice/{vid}/retry` | 202 | `vid: str` | [backend/app/voice.py](../../backend/app/voice.py) `retry` |
