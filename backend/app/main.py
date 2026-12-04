import asyncio
import hashlib
import json
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .catalog import PRODUCTS, product
from .domain import RunInput, Decision, Scenario, money
from .engine import Engine
from . import discovery, trends, groq_provider, selling, performance, launch, voice
from .store import Store, encode, event, now

load_dotenv(Path(__file__).resolve().parents[1] / '.env', override=False)


def create_app(db_path=None, mode=None, worker=True):
    store = Store(db_path or os.getenv('DATABASE_PATH', str(Path(__file__).resolve().parents[1] / 'data/dropflow.db')))
    engine = Engine(mode or os.getenv('MODEL_MODE', 'live'))

    def process_one():
        if voice.process(store, engine.mode): return True
        with store.connect() as db:
            report = next((json.loads(r['body']) for r in db.execute('SELECT body FROM reports ORDER BY rowid')
                           if json.loads(r['body'])['status'] == 'QUEUED'), None)
            if report:
                report['status'] = 'RUNNING'
                store.put(db, 'reports', report)
        if report:
            try:
                result = discovery.research(report, engine.mode)
            except Exception as exc:
                result = dict(report, status='FAILED', error=str(exc) if isinstance(exc, groq_provider.ResearchError)
                              else 'Research could not be completed. Please retry.')
            with store.connect() as db:
                store.put(db, 'reports', result)
            return True
        with store.connect() as db:
            campaign = next((json.loads(r['body']) for r in db.execute('SELECT body FROM campaigns ORDER BY rowid')
                             if json.loads(r['body'])['status'] == 'QUEUED'), None)
            if campaign:
                campaign['status'] = 'RUNNING'
                store.put(db, 'campaigns', campaign)
        if campaign:
            try:
                result = selling.generate(campaign, engine.mode)
            except Exception as exc:
                result = dict(campaign, status='FAILED', error=str(exc) if isinstance(exc, groq_provider.ResearchError)
                              else 'Campaign generation could not be completed. Please retry.')
            with store.connect() as db:
                store.put(db, 'campaigns', result)
            return True
        # One local worker. Marking RUNNING is a durable claim; restart returns it to QUEUED.
        with store.connect() as db:
            queued = next((json.loads(r['body']) for r in db.execute('SELECT body FROM runs ORDER BY rowid')
                           if json.loads(r['body'])['status'] == 'QUEUED'), None)
            if not queued:
                return False
            queued['status'] = 'RUNNING'
            store.put(db, 'runs', queued)
        try:
            result = engine.execute(queued)
        except Exception as exc:
            result = queued
            result['status'] = 'FAILED'
            # Never expose provider exceptions, which may contain credentials or request payloads.
            result['error'] = str(exc) if isinstance(exc, groq_provider.ResearchError) else 'Workflow failed. Please retry.'
            result['error_type'] = type(exc).__name__
            event(result, 'Workflow stopped', result['error'], 'warning')
        with store.connect() as db:
            store.put(db, 'runs', result)
        return True

    async def loop():
        while True:
            await asyncio.to_thread(process_one)
            await asyncio.sleep(0.3)

    @asynccontextmanager
    async def lifespan(app):
        # Single-process local demo only. Multiple uvicorn workers are deliberately unsupported.
        with store.connect() as db:
            for row in db.execute('SELECT body FROM runs').fetchall():
                run = json.loads(row['body'])
                if run['status'] in ('RUNNING', 'QUEUED') and run.get('dataset') != 'india-v2':
                    run['status'] = 'FAILED'
                    run['error'] = 'This unfinished run predates the India catalogue. Start a new INR run.'
                    run['legacy_input'] = True
                    store.put(db, 'runs', run)
                elif run['status'] == 'RUNNING':
                    run['status'] = 'QUEUED'
                    store.put(db, 'runs', run)
        with store.connect() as db:
            for row in db.execute('SELECT body FROM reports').fetchall():
                report = json.loads(row['body'])
                if report['status'] == 'RUNNING':
                    report['status'] = 'QUEUED'
                    store.put(db, 'reports', report)
        with store.connect() as db:
            for row in db.execute('SELECT body FROM campaigns').fetchall():
                campaign = json.loads(row['body'])
                if campaign['status'] == 'RUNNING':
                    campaign['status'] = 'QUEUED'
                    store.put(db, 'campaigns', campaign)
        with store.connect() as db:
            for row in db.execute('SELECT body FROM voices').fetchall():
                item = json.loads(row['body'])
                if item['status'] == 'RUNNING':
                    item['status'] = 'QUEUED'
                    store.put(db, 'voices', item)
        task = asyncio.create_task(loop()) if worker else None
        yield
        if task:
            task.cancel()
            try: await task
            except asyncio.CancelledError: pass

    app = FastAPI(title='DropFlow Orchestrator', version='0.1.0', lifespan=lifespan)
    app.include_router(voice.router(store, engine.mode))
    app.state.store = store
    app.state.process_one = process_one
    app.add_middleware(CORSMiddleware, allow_origins=[os.getenv('FRONTEND_ORIGIN', 'http://localhost:3000'), 'http://127.0.0.1:3000'],
                       allow_methods=['GET', 'POST'], allow_headers=['Content-Type', 'Idempotency-Key'])

    def get_run(db, rid):
        run = store.get(db, 'runs', rid)
        if not run: raise HTTPException(404, 'Run not found')
        return run

    @app.get('/api/v1/health')
    @app.get('/')
    def health():
        return dict(status='ok', mode=engine.mode, provider='Groq', model=os.getenv('GROQ_MODEL', groq_provider.DEFAULT_MODEL),
                    llm_configured=groq_provider.configured(), commerce='simulated', dataset='india-v2', currency='INR', country='IN')

    @app.get('/api/v1/trends')
    def trend_signals():
        return trends.snapshot()

    @app.get('/api/v1/research')
    def research_reports():
        return store.all('reports')

    @app.post('/api/v1/research', status_code=202)
    def create_research(payload: discovery.DiscoveryInput, idempotency_key: str = Header(min_length=1, max_length=100)):
        inputs = payload.model_dump(mode='json')
        fingerprint = encode(inputs)
        key = 'research:' + idempotency_key
        with store.connect() as db:
            old = db.execute('SELECT * FROM requests WHERE key=?', (key,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint:
                    raise HTTPException(409, 'Request key already used with different inputs')
                return store.get(db, 'reports', old['run_id'])
            if engine.mode != 'demo' and not groq_provider.configured():
                raise HTTPException(503, 'Add GROQ_API_KEY to backend/.env and restart the backend to enable Groq research.')
            report = dict(id=str(uuid4()), status='QUEUED', input=inputs, created_at=now(), mode=engine.mode, currency='INR', country='IN')
            store.put(db, 'reports', report)
            db.execute('INSERT INTO requests VALUES(?,?,?)', (key, fingerprint, report['id']))
            return report

    @app.get('/api/v1/research/{rid}')
    def research_detail(rid: str):
        with store.connect() as db:
            report = store.get(db, 'reports', rid)
            if not report: raise HTTPException(404, 'Research report not found')
            return report

    @app.post('/api/v1/research/{rid}/retry', status_code=202)
    def retry_research(rid: str):
        if engine.mode != 'demo' and not groq_provider.configured():
            raise HTTPException(503, 'Configure GROQ_API_KEY in backend/.env first.')
        with store.connect() as db:
            report = store.get(db, 'reports', rid)
            if not report: raise HTTPException(404, 'Research report not found')
            if report['status'] != 'FAILED': raise HTTPException(409, 'Only failed research can be retried')
            report['status'] = 'QUEUED'
            report.pop('error', None)
            store.put(db, 'reports', report)
            return report

    @app.get('/api/v1/launches')
    def launches():
        return store.all('launches')

    @app.post('/api/v1/launches', status_code=201)
    def create_launch(payload: launch.LaunchInput, idempotency_key: str = Header(min_length=1, max_length=100)):
        inputs = payload.model_dump(mode='json')
        key, fingerprint = 'launch:' + idempotency_key, encode(inputs)
        with store.connect() as db:
            old = db.execute('SELECT * FROM requests WHERE key=?', (key,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint:
                    raise HTTPException(409, 'Request key already used with different inputs')
                return store.get(db, 'launches', old['run_id'])
            item = dict(id=str(uuid4()), input=inputs, tasks=launch.tasks(payload), created_at=now())
            store.put(db, 'launches', item)
            db.execute('INSERT INTO requests VALUES(?,?,?)', (key, fingerprint, item['id']))
            return item

    @app.post('/api/v1/launches/{lid}/tasks/{tid}')
    def update_launch_task(lid: str, tid: str, payload: launch.TaskUpdate):
        with store.connect() as db:
            item = store.get(db, 'launches', lid)
            if not item: raise HTTPException(404, 'Launch plan not found')
            task = next((t for t in item['tasks'] if t['id'] == tid), None)
            if not task: raise HTTPException(404, 'Task not found')
            task.update(payload.model_dump())
            item['updated_at'] = now()
            store.put(db, 'launches', item)
            return item

    @app.get('/api/v1/performance')
    def measurements():
        return store.all('measurements')

    @app.post('/api/v1/performance', status_code=201)
    def save_measurement(payload: performance.Measurement, idempotency_key: str = Header(min_length=1, max_length=100)):
        inputs = payload.model_dump(mode='json')
        key, fingerprint = 'performance:' + idempotency_key, encode(inputs)
        with store.connect() as db:
            old = db.execute('SELECT * FROM requests WHERE key=?', (key,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint:
                    raise HTTPException(409, 'Request key already used with different inputs')
                return store.get(db, 'measurements', old['run_id'])
            measurement = dict(id=str(uuid4()), input=inputs, metrics=performance.calculate(inputs), created_at=now())
            store.put(db, 'measurements', measurement)
            db.execute('INSERT INTO requests VALUES(?,?,?)', (key, fingerprint, measurement['id']))
            return measurement

    @app.get('/api/v1/campaigns')
    def campaigns():
        return store.all('campaigns')

    @app.post('/api/v1/campaigns', status_code=202)
    def create_campaign(payload: selling.CampaignInput, idempotency_key: str = Header(min_length=1, max_length=100)):
        inputs = payload.model_dump(mode='json')
        inputs['platforms'] = sorted(set(inputs['platforms']))
        key, fingerprint = 'campaign:' + idempotency_key, encode(inputs)
        with store.connect() as db:
            old = db.execute('SELECT * FROM requests WHERE key=?', (key,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint:
                    raise HTTPException(409, 'Request key already used with different inputs')
                return store.get(db, 'campaigns', old['run_id'])
            if engine.mode != 'demo' and not groq_provider.configured():
                raise HTTPException(503, 'Campaign generation is temporarily unavailable. Please try again later.')
            campaign = dict(id=str(uuid4()), status='QUEUED', input=inputs, created_at=now(), mode=engine.mode)
            store.put(db, 'campaigns', campaign)
            db.execute('INSERT INTO requests VALUES(?,?,?)', (key, fingerprint, campaign['id']))
            return campaign

    @app.get('/api/v1/campaigns/{cid}')
    def campaign_detail(cid: str):
        with store.connect() as db:
            campaign = store.get(db, 'campaigns', cid)
            if not campaign: raise HTTPException(404, 'Campaign not found')
            return campaign

    @app.post('/api/v1/campaigns/{cid}/retry', status_code=202)
    def retry_campaign(cid: str):
        with store.connect() as db:
            campaign = store.get(db, 'campaigns', cid)
            if not campaign: raise HTTPException(404, 'Campaign not found')
            if campaign['status'] != 'FAILED': raise HTTPException(409, 'Only failed campaigns can be retried')
            if engine.mode != 'demo' and not groq_provider.configured():
                raise HTTPException(503, 'Campaign generation is temporarily unavailable. Please try again later.')
            campaign['status'] = 'QUEUED'
            campaign.pop('error', None)
            store.put(db, 'campaigns', campaign)
            return campaign

    @app.get('/api/v1/catalog/products')
    def catalog(): return PRODUCTS

    @app.get('/api/v1/runs')
    def runs(): return store.all('runs')

    @app.post('/api/v1/runs', status_code=202)
    def create_run(payload: RunInput, idempotency_key: str = Header(min_length=1, max_length=100)):
        if not product(payload.product_id): raise HTTPException(422, 'Choose a catalogue product')
        inputs = payload.model_dump(mode='json')
        fingerprint = hashlib.sha256(encode(inputs).encode()).hexdigest()
        with store.connect() as db:
            old = db.execute('SELECT * FROM requests WHERE key=?', (idempotency_key,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint: raise HTTPException(409, 'Request key already used with different inputs')
                return get_run(db, old['run_id'])
            run = dict(id=str(uuid4()), status='QUEUED', input=inputs, mode=engine.mode, created_at=now(), events=[], version=0, currency='INR', dataset='india-v2')
            event(run, 'Workflow queued', 'Your constraints are saved. Research and sourcing will run next.', 'pending')
            store.put(db, 'runs', run)
            db.execute('INSERT INTO requests VALUES(?,?,?)', (idempotency_key, fingerprint, run['id']))
            return run

    @app.get('/api/v1/runs/{rid}')
    def run_detail(rid: str):
        with store.connect() as db: return get_run(db, rid)

    @app.post('/api/v1/runs/{rid}/retry', status_code=202)
    def retry(rid: str):
        with store.connect() as db:
            run = get_run(db, rid)
            if run.get('legacy_input'): raise HTTPException(409, 'Start a new INR run; legacy dollar inputs cannot be reused.')
            if run['status'] != 'FAILED': raise HTTPException(409, 'Only failed runs can be retried')
            run['status'] = 'QUEUED'
            run.pop('error', None)
            event(run, 'Retry queued', 'Retry requested by operator.', 'pending')
            store.put(db, 'runs', run)
            return run

    @app.post('/api/v1/runs/{rid}/decision')
    def decide(rid: str, payload: Decision):
        conflict = False
        with store.connect() as db:
            run = get_run(db, rid)
            proposal = run.get('proposal')
            if not proposal or proposal['version'] != payload.version or proposal['action_hash'] != payload.action_hash:
                raise HTTPException(409, 'Proposal changed. Review the latest version.')
            previous = run.get('decision')
            if previous and previous['version'] == payload.version:
                if previous['decision'] != payload.decision: raise HTTPException(409, 'This proposal already has a different decision')
                return run
            if run['status'] != 'WAITING_APPROVAL': raise HTTPException(409, 'Run is not awaiting approval')
            if proposal['expires_at'] < time.time():
                event(run, 'Quote expired', 'A fresh proposal needs approval.', 'warning')
                run = engine.replan(run)
                store.put(db, 'runs', run)
                conflict = True
            else:
                run['decision'] = payload.model_dump()
                if payload.decision == 'reject':
                    run['status'] = 'REJECTED'
                    event(run, 'Proposal rejected', 'No simulated order was placed.', 'warning')
                else:
                    selected = next(o for o in run['offers'] if o['id'] == proposal['action']['offer_id'])
                    if not selected['eligible'] or selected['stock'] < 1 or selected['revision'] != proposal['action']['revision']:
                        raise HTTPException(409, 'Offer changed. Review the latest proposal.')
                    # Mock purchase and run state share one atomic transaction in this initial slice.
                    # UNIQUE(run_id) is a second guard against duplicate approval / process retry.
                    order = dict(id='DEMO-' + rid[:8].upper(), run_id=rid, created_at=now(), status='CONFIRMED',
                                 product=run['product'], supplier=proposal['supplier'], margin=proposal['margin'],
                                 amount=proposal['action']['landed'], events=[dict(at=now(), title='Simulated order confirmed')],
                                 exception=None)
                    db.execute('INSERT INTO orders(id,run_id,body) VALUES(?,?,?)', (order['id'], rid, encode(order)))
                    run['status'] = 'SUCCEEDED'
                    run['order_id'] = order['id']
                    event(run, 'Operator approved', f"Approved proposal v{payload.version}.")
                    event(run, 'Simulated order confirmed', f"{order['id']} recorded. No real payment or purchase occurred.")
                store.put(db, 'runs', run)
        if conflict: raise HTTPException(409, 'Quote expired. A fresh proposal is ready for review.')
        return run

    @app.post('/api/v1/runs/{rid}/scenario')
    def scenario(rid: str, payload: Scenario):
        fingerprint = encode({'run_id': rid, **payload.model_dump()})
        with store.connect() as db:
            run = get_run(db, rid)
            old = db.execute('SELECT fingerprint FROM events WHERE key=?', (payload.event_id,)).fetchone()
            if old:
                if old['fingerprint'] != fingerprint: raise HTTPException(409, 'Event ID already used')
                return run
            if payload.kind in ('stockout', 'price_increase'):
                if run['status'] != 'WAITING_APPROVAL': raise HTTPException(409, 'A pending proposal is required')
                if run['version'] >= 4: raise HTTPException(409, 'Demo replan limit reached. Start another run.')
                offer = next(o for o in run['offers'] if o['id'] == run['proposal']['action']['offer_id'])
                if payload.kind == 'stockout': offer['stock'] = 0
                else:
                    from decimal import Decimal
                    offer['shipping'] = money(Decimal(offer['shipping']) + (100 if run['product'].get('currency') == 'INR' else 3))
                offer['revision'] += 1
                event(run, 'Supplier change detected', f"{offer['name']}: {payload.kind.replace('_', ' ')}. Previous proposal invalidated.", 'warning')
                run = engine.replan(run)
            else:
                if not run.get('order_id'): raise HTTPException(409, 'An approved order is required')
                order = store.get(db, 'orders', run['order_id'])
                if order['status'] == 'DELIVERED': raise HTTPException(409, 'Delivered orders cannot receive further demo tracking events')
                if payload.kind == 'delay':
                    order['status'] = 'DELAYED'
                    if not order['exception']:
                        order['exception'] = dict(id='CASE-' + rid[:8], status='OPEN', reason='Shipment has not moved within the demo delivery window.',
                            draft=f"Hello, we are checking the delivery status of your {order['product']['name']}. We do not have a confirmed arrival date yet. We will update you when tracking changes.")
                    title = 'Delivery delay detected'
                else:
                    order['status'] = 'DELIVERED'
                    if order['exception']: order['exception']['status'] = 'RESOLVED'
                    title = 'Delivery confirmed'
                order['events'].append(dict(at=now(), title=title))
                store.put(db, 'orders', order)
                event(run, title, 'Synthetic tracking event recorded. Customer messages remain drafts.', 'warning' if payload.kind == 'delay' else 'success')
            db.execute('INSERT INTO events VALUES(?,?)', (payload.event_id, fingerprint))
            store.put(db, 'runs', run)
            return run

    @app.get('/api/v1/orders')
    def orders(): return store.all('orders')

    return app

app = create_app()
