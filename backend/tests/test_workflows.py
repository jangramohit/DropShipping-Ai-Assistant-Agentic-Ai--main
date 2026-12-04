import time
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.domain import margin

@pytest.fixture
def app(tmp_path):
    return create_app(tmp_path / 'demo.db', mode='demo', worker=False)

@pytest.fixture
def client(app):
    with TestClient(app) as c:
        yield c


def start(client, app, **overrides):
    payload = dict(product_id='desk-lamp', sale_price='1499.00', **overrides)
    response = client.post('/api/v1/runs', json=payload, headers={'Idempotency-Key': str(uuid4())})
    assert response.status_code == 202
    rid = response.json()['id']
    app.state.process_one()
    return client.get(f'/api/v1/runs/{rid}').json()


def decision(client, run, choice='approve'):
    return client.post(f"/api/v1/runs/{run['id']}/decision", json=dict(version=run['proposal']['version'], action_hash=run['proposal']['action_hash'], decision=choice))


def inject(client, run, kind, event_id=None):
    return client.post(f"/api/v1/runs/{run['id']}/scenario", json=dict(kind=kind, event_id=event_id or str(uuid4())))


def test_catalogue(client):
    products = client.get('/api/v1/catalog/products').json()
    assert len(products) == 12
    assert all(p['evidence'][0]['synthetic'] for p in products)


def test_margin_and_variant_guard(client, app):
    run = start(client, app)
    assert run['status'] == 'WAITING_APPROVAL'
    assert run['proposal']['margin']['contribution'] == '624.00'
    assert run['proposal']['margin']['before_ads'] == '824.00'
    assert round(float(run['proposal']['margin']['rate']), 4) == 0.4163
    assert run['offers'][2]['eligible'] is False
    assert 'Variant does not match' in run['offers'][2]['reasons']
    assert client.get('/api/v1/orders').json() == []


def test_approval_duplicate_and_conflicting_decision(client, app):
    run = start(client, app)
    assert decision(client, run).status_code == 200
    assert decision(client, run).status_code == 200
    assert decision(client, run, 'reject').status_code == 409
    assert len(client.get('/api/v1/orders').json()) == 1


def test_rejection_never_purchases(client, app):
    run = start(client, app)
    assert decision(client, run, 'reject').json()['status'] == 'REJECTED'
    assert decision(client, run).status_code == 409
    assert client.get('/api/v1/orders').json() == []


def test_stockout_invalidates_old_approval(client, app):
    run = start(client, app)
    new = inject(client, run, 'stockout').json()
    assert new['proposal']['action']['offer_id'] == 'atlas'
    assert new['proposal']['version'] == 2
    assert decision(client, run).status_code == 409
    assert decision(client, new).status_code == 200


def test_price_change_replans(client, app):
    run = start(client, app)
    new = inject(client, run, 'price_increase').json()
    assert new['proposal']['action']['offer_id'] == 'atlas'
    assert decision(client, run).status_code == 409


def test_no_supplier_meets_policy(client, app):
    run = start(client, app, min_margin='0.99')
    assert run['status'] == 'NEEDS_REVIEW'
    assert run['proposal'] is None
    assert not client.get('/api/v1/orders').json()


def test_quote_expiry_is_saved_before_conflict(client, app):
    run = start(client, app)
    with app.state.store.connect() as db:
        run['proposal']['expires_at'] = time.time() - 1
        app.state.store.put(db, 'runs', run)
    assert decision(client, run).status_code == 409
    fresh = client.get(f"/api/v1/runs/{run['id']}").json()
    assert fresh['proposal']['version'] == 2
    assert decision(client, fresh).status_code == 200


def test_request_idempotency(client):
    headers = {'Idempotency-Key': 'same'}
    payload = dict(product_id='desk-lamp', sale_price='1499.00')
    a = client.post('/api/v1/runs', json=payload, headers=headers)
    b = client.post('/api/v1/runs', json=payload, headers=headers)
    assert a.json()['id'] == b.json()['id']
    payload['sale_price'] = '50.00'
    assert client.post('/api/v1/runs', json=payload, headers=headers).status_code == 409


def test_delay_event_dedup_and_resolution(client, app):
    run = start(client, app)
    decision(client, run)
    assert inject(client, run, 'delay', 'event-1').status_code == 200
    assert inject(client, run, 'delay', 'event-1').status_code == 200
    order = client.get('/api/v1/orders').json()[0]
    assert order['status'] == 'DELAYED'
    assert len(order['events']) == 2
    assert order['exception']['status'] == 'OPEN'
    assert inject(client, run, 'delivered', 'event-1').status_code == 409
    assert inject(client, run, 'delivered').status_code == 200
    order = client.get('/api/v1/orders').json()[0]
    assert order['exception']['status'] == 'RESOLVED'
    assert inject(client, run, 'delay').status_code == 409


def test_approval_persists_across_restart(client, app):
    run = start(client, app)
    new_app = create_app(app.state.store.path, mode='demo', worker=False)
    with TestClient(new_app) as restarted:
        restored = restarted.get(f"/api/v1/runs/{run['id']}").json()
        assert restored['status'] == 'WAITING_APPROVAL'
        assert decision(restarted, restored).status_code == 200
    third = create_app(app.state.store.path, mode='demo', worker=False)
    with TestClient(third) as restarted:
        assert decision(restarted, run).status_code == 200
        assert len(restarted.get('/api/v1/orders').json()) == 1


def test_interrupted_research_requeues(client, app):
    run = start(client, app)
    with app.state.store.connect() as db:
        run['status'] = 'RUNNING'
        app.state.store.put(db, 'runs', run)
    new_app = create_app(app.state.store.path, mode='demo', worker=False)
    with TestClient(new_app) as restarted:
        assert restarted.get(f"/api/v1/runs/{run['id']}").json()['status'] == 'QUEUED'
        new_app.state.process_one()
        assert restarted.get(f"/api/v1/runs/{run['id']}").json()['status'] == 'WAITING_APPROVAL'


def test_concurrent_approval(client, app):
    run = start(client, app)
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda _: decision(client, run), range(4)))
    assert all(r.status_code == 200 for r in responses)
    assert len(client.get('/api/v1/orders').json()) == 1

@pytest.mark.parametrize('field,value', [('sale_price','0'),('sale_price','NaN'),('sale_price','Infinity'),('ad_cost','-1'),('min_margin','2'),('max_landed_cost','0')])
def test_bad_numbers_rejected(client, field, value):
    payload = dict(product_id='desk-lamp', sale_price='1499.00')
    payload[field] = value
    assert client.post('/api/v1/runs', json=payload, headers={'Idempotency-Key': str(uuid4())}).status_code == 422


def test_unknown_product(client):
    assert client.post('/api/v1/runs', json=dict(product_id='missing', sale_price='40'), headers={'Idempotency-Key': 'missing'}).status_code == 422


def test_missing_cost_is_not_zero():
    assert margin({}, {'cost': None, 'shipping': '5'}) is None


def test_model_failure_is_explicit_and_retryable(tmp_path, monkeypatch):
    monkeypatch.delenv('GROQ_API_KEY', raising=False)
    monkeypatch.delenv('GROQ_MODEL', raising=False)
    app = create_app(tmp_path / 'live.db', mode='live', worker=False)
    with TestClient(app) as client:
        run = start(client, app)
        assert run['status'] == 'FAILED'
        assert 'research' not in run
        assert client.post(f"/api/v1/runs/{run['id']}/retry").status_code == 202
