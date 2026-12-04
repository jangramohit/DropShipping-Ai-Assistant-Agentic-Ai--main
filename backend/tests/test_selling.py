import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app import selling, groq_provider

BRIEF=dict(product='Cotton tote',facts='Cotton fabric with two handles and an internal pocket.',audience='Indian commuters',platforms=['Instagram','Facebook'],price='799',variable_cost='400',daily_budget='500')

@pytest.fixture
def client(tmp_path):
    app=create_app(tmp_path/'test.db',mode='demo',worker=False)
    with TestClient(app) as c:
        yield c,app

def test_persist_generate_idempotency(client):
    c,app=client
    first=c.post('/api/v1/campaigns',json=BRIEF,headers={'Idempotency-Key':'a'})
    assert first.status_code==202
    cid=first.json()['id']
    assert c.post('/api/v1/campaigns',json=BRIEF,headers={'Idempotency-Key':'a'}).json()['id']==cid
    assert c.post('/api/v1/campaigns',json=dict(BRIEF,price='899'),headers={'Idempotency-Key':'a'}).status_code==409
    app.state.process_one()
    result=c.get('/api/v1/campaigns/'+cid).json()
    assert result['status']=='SUCCEEDED'
    assert result['economics']['break_even_cac']=='399'
    assert {a['platform'] for a in result['result']['ads']}==set(BRIEF['platforms'])
    assert len(result['result']['stages'])==3
    assert c.post('/api/v1/campaigns/'+cid+'/retry').status_code==409

@pytest.mark.parametrize('changes',[{'platforms':[]},{'platforms':['TikTok']},{'price':'-1'},{'variable_cost':'-1'},{'facts':' '}])
def test_invalid_input(client,changes):
    c,_=client
    assert c.post('/api/v1/campaigns',json=dict(BRIEF,**changes),headers={'Idempotency-Key':'b'}).status_code==422

def test_nonpositive_margin():
    e=selling.economics(dict(BRIEF,variable_cost='900'))
    assert e['break_even_cac']=='0' and not e['paid_ads_viable']

def test_failure_retry(client,monkeypatch):
    c,app=client
    original=selling.generate
    def fail(*args):raise RuntimeError('private-token')
    monkeypatch.setattr(selling,'generate',fail)
    cid=c.post('/api/v1/campaigns',json=BRIEF,headers={'Idempotency-Key':'c'}).json()['id']
    app.state.process_one()
    result=c.get('/api/v1/campaigns/'+cid).json()
    assert result['status']=='FAILED' and 'private-token' not in result['error']
    monkeypatch.setattr(selling,'generate',original)
    assert c.post('/api/v1/campaigns/'+cid+'/retry').status_code==202
    app.state.process_one()
    assert c.get('/api/v1/campaigns/'+cid).json()['status']=='SUCCEEDED'

def test_live_uses_provider_and_checks_platforms(monkeypatch):
    sample=selling.generate(dict(input=BRIEF),'demo')['result']
    calls=[]
    def fake(schema,context,instruction):
        calls.append(context)
        return sample,{'provider':'Groq'}
    monkeypatch.setattr(groq_provider,'generate',fake)
    assert selling.generate(dict(input=BRIEF),'live')['status']=='SUCCEEDED'
    assert calls[0]['economics']['contribution']=='399'
    sample['ads']=sample['ads'][:1]
    with pytest.raises(groq_provider.ResearchError):selling.generate(dict(input=BRIEF),'live')

def test_missing_credentials(tmp_path,monkeypatch):
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    with TestClient(create_app(tmp_path/'live.db',mode='live',worker=False)) as c:
        assert c.post('/api/v1/campaigns',json=BRIEF,headers={'Idempotency-Key':'d'}).status_code==503
        assert c.get('/api/v1/campaigns').json()==[]
