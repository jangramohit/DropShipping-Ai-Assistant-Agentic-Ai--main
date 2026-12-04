# DropFlow India — Research & Selling Studio

Contributor/agent entry: [AGENTS.md](AGENTS.md). The [context index](docs/index.md) routes to current product, architecture, commands, runbooks and work plans. Earlier roadmap documents are retained as historical context.

An India-first product research workspace. Enter a niche or product idea, choose your audience and Indian market, set an INR retail budget, and generate a saved research report using **Groq**.

## What's implemented

- Overview with separate Research, Selling Studio, Customer Voice and Launch Planner tools.
- Customer Voice: paste reviews or upload CSV, analyse evidence-linked themes, and send proposed supplier checks to a launch plan.
- AI discovery studio for arbitrary product/niche queries.
- Launch Planner: dated operational checklist, sourcing and fulfilment tasks, blocker notes, saved progress and task filters.
- India Google Trends RSS signals with source links, publication dates, retrieval timestamps, and a 10-minute cache.
- Groq research reports: 3–6 product hypotheses, target buyers, seasonal context, retail price-test ranges, domestic sourcing directions, risks, and validation steps.
- Region selection: All India, metros, Tier 2/3 cities, and North/South/East/West India.
- English, Hindi, or Hinglish output requests.
- Saved reports, restart recovery, research history, and JSON exports.
- Selling Studio: saved platform-specific ad drafts for Instagram, Facebook and YouTube Shorts using Groq.
- Confirmed product facts, English/Hindi/Hinglish briefs, copy/export controls, and staged growth plans.
- INR contribution and break-even acquisition cost from your price and variable costs.
- Catalogue, order previews and approvals removed from navigation. Legacy backend routes/data retained for compatibility.
- Existing saved USD runs keep their original currency; they are not converted or relabeled.

**Search attention is not sales demand.** Google's trending topics can be unrelated to products. Groq is instructed to cite only relevant supplied signals and label unsupported ideas as hypotheses. No invented sales totals, growth percentages, or popularity scores are supplied by the app. Source-ID validation prevents nonexistent references; it does not independently prove every generated claim.

**India-first does not mean verified Made in India.** Manufacturing origin, supplier legitimacy, and actual costs must be checked. Catalogue offers and commerce actions remain simulated. INR pricing suggestions are hypotheses, not verified supplier quotes. Margin estimates exclude fixed overhead and any taxes not represented in your inputs.

## Configure Groq

The API key is read only by the Python backend. Never add it to React source or a `REACT_APP_*` variable.

1. Create a key in [Groq Console](https://console.groq.com/keys).
2. Copy `backend/.env.example` to `backend/.env` if that file does not already exist.
3. Configure:

```dotenv
MODEL_MODE=live
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-120b
FRONTEND_ORIGIN=http://localhost:3000
```

4. Restart the backend. The first successful research report or campaign confirms inference works.

The model is configurable. Check [Groq's supported models](https://console.groq.com/docs/models) for account availability. The backend uses Groq's chat-completions HTTP API, JSON mode, local Pydantic validation, and at most one schema-repair attempt. Authentication, rate-limit, timeout, and invalid-output errors are surfaced without exposing secrets. See [Groq output documentation](https://console.groq.com/docs/structured-outputs).

Without a key, the app still displays saved reports and the public trend feed, but personalized Groq research requires configuration. It never silently pretends a template is an LLM result.

Optional offline/sample mode: `MODEL_MODE=demo`. Sample discovery reports are explicitly fixed examples that **do not analyze the user's query**. They are useful for UI demonstrations and deterministic testing.

## Start locally

Tested with Python 3.13 and Node 24. Use one backend process; this is a local single-user app.

```sh
cd backend
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```sh
cd frontend
npm ci
npm start
```

Open [http://localhost:3000](http://localhost:3000). API documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Records persist in `backend/data/dropflow.db`. Interrupted research is requeued after restart. Do not start multiple backends against that file. `DATABASE_PATH` can select another database. `REACT_APP_API_URL` can override the frontend API base URL; the default is `http://127.0.0.1:8000/api/v1`.

## Try it

- Enter **“affordable artisan gifts for Indian homes”**.
- Select **Tier 2 & 3 cities**, **Hinglish**, and a **₹2,000** retail cap.
- Run Groq research, inspect the evidence status on every idea, and follow the validation steps.
- Export the report or return to it from the research shelf.
- For a separate simulated margin exercise, the retained legacy API supports catalogue runs; there is currently no Product lab page. The Arc desk lamp defaults are ₹1,499 revenue, ₹450 item cost, ₹80 freight, ₹45 fees, ₹100 loss reserve, and ₹200 ad cost: **₹624 estimated contribution**. See the [API inventory](docs/generated/api-reference.md).

## Tests

```sh
cd backend
DATABASE_PATH=/tmp/dropflow-context-import.db MODEL_MODE=demo GROQ_API_KEY= venv/bin/python -m pytest -q
```

Browser tests require a sample-mode backend. To avoid modifying your normal records, start a disposable backend and a second frontend:

```sh
# From backend/
MODEL_MODE=demo DATABASE_PATH=/tmp/dropflow-india-e2e.db FRONTEND_ORIGIN=http://localhost:3001 venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8001

# From frontend/, another terminal
PORT=3001 REACT_APP_API_URL=http://127.0.0.1:8001/api/v1 BROWSER=none npm start

# From frontend/, another terminal
npx playwright install chromium
E2E_BASE_URL=http://localhost:3001 npm run test:e2e
npm run build
```

Provider tests mock Groq responses and verify request formatting, error handling, bounded repair, source validation, and persistence. They are not proof of live inference. Live inference must be verified with your own configured key.

## Current boundaries

There are no real supplier integrations, verified sales feeds, payments, messages, or automatic listing publication. Regional product relevance and language output are model suggestions, not measured regional market data. The public trend source can be unavailable; the app reports that condition instead of manufacturing a replacement trend list.

The earlier orchestration roadmap is retained in [implementation-plan.md](docs/implementation-plan.md), and the feature chronology in [implementation-status.md](docs/implementation-status.md). Use [current requirements](docs/product/requirements.md) for present scope and [testing](docs/engineering/testing.md) for isolation and verification limits.
