---
status: generated
owner: unknown
---

# Dependency inventory

Generated; do not edit manually. Refresh from repository root with `python3 scripts/context/refresh-generated-context`.

Source fingerprint: `f7838c4ae715da94822d1120d8386ce1b6d4767486f6e9cf3934a2bb02ed60f3`. No application imports, local dotenv values, runtime databases or network calls are used.

Declared direct dependencies and static imports; not a transitive lockfile/security audit. Frontend side-effect CSS imports are included. Dynamic imports are not resolved.

## Backend direct requirements

```text
# Tested on Python 3.13.5. Install: python -m pip install -r requirements.txt
fastapi==0.141.1
uvicorn==0.52.4
pydantic==2.13.5
python-dotenv==1.2.3
langgraph==1.2.11
httpx==0.28.1
pytest==9.1.1
```

## Frontend direct requirements

| Group | Package | Declared version |
|---|---|---|
| dependencies | @testing-library/dom | `^10.4.1` |
| dependencies | @testing-library/jest-dom | `^6.8.0` |
| dependencies | @testing-library/react | `^16.3.0` |
| dependencies | @testing-library/user-event | `^13.5.0` |
| dependencies | react | `^19.1.1` |
| dependencies | react-dom | `^19.1.1` |
| dependencies | react-scripts | `5.0.1` |
| dependencies | web-vitals | `^2.1.4` |
| devDependencies | @playwright/test | `^1.64.0` |

## Source imports

| Module | Imports |
|---|---|
| [backend/app/discovery.py](../../backend/app/discovery.py) | `. (groq_provider, trends)`, `.catalog (PRODUCTS)`, `.store (now)`, `decimal (Decimal)`, `pydantic (BaseModel, Field, ConfigDict, model_validator)`, `typing (Literal)` |
| [backend/app/domain.py](../../backend/app/domain.py) | `decimal (Decimal, ROUND_HALF_UP)`, `pydantic (BaseModel, Field, ConfigDict)`, `typing (Literal)` |
| [backend/app/engine.py](../../backend/app/engine.py) | `.catalog (product)`, `.domain (ResearchOutput, margin, money)`, `.groq_provider (generate, ResearchError)`, `.store (encode, event)`, `decimal (Decimal)`, `hashlib`, `json`, `langgraph.graph (StateGraph, START, END)`, `time`, `typing (TypedDict)` |
| [backend/app/groq_provider.py](../../backend/app/groq_provider.py) | `httpx`, `json`, `os`, `pydantic (ValidationError)` |
| [backend/app/launch.py](../../backend/app/launch.py) | `datetime (date, timedelta)`, `pydantic (BaseModel, ConfigDict, Field)`, `typing (Literal)` |
| [backend/app/main.py](../../backend/app/main.py) | `. (discovery, trends, groq_provider, selling, performance, launch, voice)`, `.catalog (PRODUCTS, product)`, `.domain (RunInput, Decision, Scenario, money)`, `.engine (Engine)`, `.store (Store, encode, event, now)`, `asyncio`, `contextlib (asynccontextmanager)`, `decimal (Decimal)`, `dotenv (load_dotenv)`, `fastapi (FastAPI, Header, HTTPException)`, `fastapi.middleware.cors (CORSMiddleware)`, `hashlib`, `json`, `os`, `pathlib (Path)`, `time`, `uuid (uuid4)` |
| [backend/app/performance.py](../../backend/app/performance.py) | `datetime (date)`, `decimal (Decimal)`, `pydantic (BaseModel, ConfigDict, Field, model_validator)`, `typing (Literal)` |
| [backend/app/selling.py](../../backend/app/selling.py) | `. (groq_provider)`, `.store (now)`, `decimal (Decimal)`, `pydantic (BaseModel, ConfigDict, Field)`, `typing (Literal)` |
| [backend/app/store.py](../../backend/app/store.py) | `contextlib (contextmanager)`, `datetime (datetime, timezone)`, `json`, `pathlib (Path)`, `sqlite3` |
| [backend/app/trends.py](../../backend/app/trends.py) | `.store (now)`, `datetime (datetime, timezone, timedelta)`, `email.utils (parsedate_to_datetime)`, `hashlib`, `httpx`, `threading`, `time`, `urllib.parse (urlencode)`, `xml.etree.ElementTree` |
| [backend/app/voice.py](../../backend/app/voice.py) | `. (groq_provider)`, `.store (now, encode)`, `csv`, `fastapi (APIRouter, Header, HTTPException)`, `io`, `json`, `pydantic (BaseModel, ConfigDict, Field)`, `typing (Literal)`, `uuid (uuid4)` |
| [frontend/src/App.js](../../frontend/src/App.js) | `./App.css`, `./CustomerVoice`, `./LandingPage`, `./LaunchPlanner`, `./MarketResearch`, `./SellingStudio`, `./bauhaus.css`, `./minimal.css`, `./selling.css`, `react` |
| [frontend/src/CustomerVoice.js](../../frontend/src/CustomerVoice.js) | `./presentation`, `react` |
| [frontend/src/LandingPage.js](../../frontend/src/LandingPage.js) | `./landing.css`, `react` |
| [frontend/src/LaunchPlanner.js](../../frontend/src/LaunchPlanner.js) | `./presentation`, `react` |
| [frontend/src/MarketResearch.js](../../frontend/src/MarketResearch.js) | `./presentation`, `react` |
| [frontend/src/PerformanceTracker.js](../../frontend/src/PerformanceTracker.js) | `./presentation`, `react` |
| [frontend/src/SellingStudio.js](../../frontend/src/SellingStudio.js) | `./presentation`, `react` |
| [frontend/src/index.js](../../frontend/src/index.js) | `./App`, `./index.css`, `react`, `react-dom/client` |
| [frontend/src/presentation.js](../../frontend/src/presentation.js) | none |
