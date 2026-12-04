import json
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from unittest.mock import Mock
import httpx
import pytest
from fastapi.testclient import TestClient
from app import trends, discovery, groq_provider
from app.main import create_app
from app.discovery import DiscoveryOutput

@pytest.fixture
def source(monkeypatch):
    result = dict(status='available', fetched_at=datetime.now(timezone.utc).isoformat(), country='IN', source_url=trends.URL,
                  signals=[dict(id='trend-test',title='handmade gifts',published_at=datetime.now(timezone.utc).isoformat(),approximate_searches='100+',url='https://trends.google.com/trends/explore?geo=IN&q=gifts')])
    monkeypatch.setattr(trends,'snapshot',lambda:result)
    return result

@pytest.fixture
def output():
    idea = dict(name='Handblock cotton tote',category='Gifting',rationale='A gifting hypothesis.',audience='Indian gift buyers',
                trend_assessment='Search attention only; sales not established.',evidence_ids=['trend-test'],price_low='499',price_high='799',
                seasonality='Validate year-round and festive demand.',sourcing_direction='Seek domestic suppliers and verify origin.',
                risks=['Demand not validated'],validation_steps=['Compare 90-day searches','Obtain two supplier quotes'])
    return dict(summary='Test gift ideas in India.',market_caveat='Hypotheses only.',ideas=[dict(idea) for _ in range(3)])

def test_feed_filters_stale_and_links_india():
    today=format_datetime(datetime.now(timezone.utc)); stale=format_datetime(datetime.now(timezone.utc)-timedelta(days=9))
    xml=f'<rss xmlns:ht="https://trends.google.com/trending/rss"><channel><item><title>cotton gifts</title><pubDate>{today}</pubDate><ht:approx_traffic>200+</ht:approx_traffic></item><item><title>old</title><pubDate>{stale}</pubDate></item></channel></rss>'
    result=trends.parse_feed(xml)
    assert len(result)==1
    assert 'geo=IN' in result[0]['url']
    assert result[0]['approximate_searches']=='200+'

def test_feed_failure_never_fabricates_signals(monkeypatch):
    monkeypatch.setattr(trends,'_cache',None)
    def fail(*a,**k): raise httpx.ConnectError('offline')
    monkeypatch.setattr(trends.httpx,'get',fail)
    result=trends.snapshot()
    assert result['status']=='unavailable'
    assert result['signals']==[]
    monkeypatch.setattr(trends,'_cache',None)

def test_live_requires_key(tmp_path,monkeypatch):
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    app=create_app(tmp_path/'app.db',mode='live',worker=False)
    with TestClient(app) as c:
        assert c.get('/api/v1/health').json()['provider']=='Groq'
        assert not c.get('/api/v1/health').json()['llm_configured']
        r=c.post('/api/v1/research',json={'query':'gifts'},headers={'Idempotency-Key':'x'})
        assert r.status_code==503
        assert not c.get('/api/v1/research').json()


def test_groq_wire_protocol(monkeypatch,output):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    response=httpx.Response(200,json={'choices':[{'message':{'content':json.dumps(output)}}],'usage':{'total_tokens':100}})
    mocked=Mock(return_value=response)
    monkeypatch.setattr(groq_provider.httpx,'post',mocked)
    result,meta=groq_provider.generate(DiscoveryOutput,{'country':'India'},'Research physical products')
    assert result['ideas'][0]['name']=='Handblock cotton tote'
    assert mocked.call_args.args[0]=='https://api.groq.com/openai/v1/chat/completions'
    assert mocked.call_args.kwargs['headers']['Authorization']=='Bearer test-secret'
    assert mocked.call_args.kwargs['json']['response_format']=={'type':'json_object'}
    assert meta['usage']['total_tokens']==100
    assert 'test-secret' not in json.dumps(meta)

@pytest.mark.parametrize('status',[401,403,429,500])
def test_provider_error_does_not_leak_secret(monkeypatch,status):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    monkeypatch.setattr(groq_provider.httpx,'post',lambda *a,**k:httpx.Response(status,text='test-secret raw internal error'))
    with pytest.raises(groq_provider.ResearchError) as e:
        groq_provider.generate(DiscoveryOutput,{},'Research')
    assert 'test-secret' not in str(e.value)

def test_invalid_output_has_bounded_repair(monkeypatch):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    mocked=Mock(return_value=httpx.Response(200,json={'choices':[{'message':{'content':'{"bad":true}'}}]}))
    monkeypatch.setattr(groq_provider.httpx,'post',mocked)
    with pytest.raises(groq_provider.ResearchError): groq_provider.generate(DiscoveryOutput,{},'Research')
    assert mocked.call_count==2

def test_discovery_saved_with_real_provider_contract(tmp_path,monkeypatch,source,output):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    monkeypatch.setattr(groq_provider,'generate',lambda *a,**k:(output,{'provider':'Groq','model':'test','usage':{}}))
    app=create_app(tmp_path/'app.db',mode='live',worker=False)
    with TestClient(app) as c:
        body=dict(query='affordable artisan gifts',region='Tier 2 & 3 cities',language='Hinglish',max_price='1000')
        r=c.post('/api/v1/research',json=body,headers={'Idempotency-Key':'a'}).json()
        assert r['status']=='QUEUED'
        assert c.post('/api/v1/research',json=body,headers={'Idempotency-Key':'a'}).json()['id']==r['id']
        app.state.process_one()
        report=c.get('/api/v1/research/'+r['id']).json()
        assert report['status']=='SUCCEEDED'
        assert report['currency']=='INR'
        assert report['result']['ideas'][0]['evidence_status']=='Search-signal hypothesis'
        assert report['sources']['signals'][0]['id']=='trend-test'
    with TestClient(create_app(app.state.store.path,mode='live',worker=False)) as c:
        assert c.get('/api/v1/research/'+r['id']).json()['status']=='SUCCEEDED'

def test_unknown_citations_rejected(monkeypatch,source,output):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    output['ideas'][0]['evidence_ids']=['invented-id']
    monkeypatch.setattr(groq_provider,'generate',lambda *a,**k:(output,{}))
    with pytest.raises(groq_provider.ResearchError,match='unknown source'):
        discovery.research({'input':{'query':'gifts','max_price':'1000'}},'live')

def test_over_budget_rejected(monkeypatch,source,output):
    monkeypatch.setenv('GROQ_API_KEY','test-secret')
    monkeypatch.setattr(groq_provider,'generate',lambda *a,**k:(output,{}))
    with pytest.raises(groq_provider.ResearchError,match='retail budget'):
        discovery.research({'input':{'query':'gifts','max_price':'500'}},'live')

def test_demo_explicitly_not_personalized(source):
    report=discovery.research({'input':{'query':'something unusual','max_price':'2000'}},'demo')
    assert 'do not analyze your query' in report['result']['summary']
    assert all(not i['evidence_ids'] for i in report['result']['ideas'])

def test_legacy_queued_currency_is_not_silently_reinterpreted(tmp_path):
    app=create_app(tmp_path/'legacy.db',mode='demo',worker=False)
    with app.state.store.connect() as db:
        app.state.store.put(db,'runs',dict(id='old-us-run',status='QUEUED',input={'product_id':'desk-lamp','sale_price':'40.00'},events=[]))
    with TestClient(app) as c:
        run=c.get('/api/v1/runs/old-us-run').json()
        assert run['status']=='FAILED'
        assert run['legacy_input'] is True
        assert c.post('/api/v1/runs/old-us-run/retry').status_code==409
