import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.performance import calculate, Measurement

DATA=dict(name='Tote creative A',platform='Instagram',start_date='2026-10-01',end_date='2026-10-07',spend='500',clicks=100,orders=10,returns=2,price='799',cost='400',return_loss='100')

def test_return_adjusted_economics():
    m=calculate(DATA)
    assert m['retained_orders']==8
    assert m['net_contribution']=='2592.00'
    assert m['cac']=='62.50'
    assert m['break_even_cac']=='386.50'
    assert m['roas']=='12.78'

def test_zero_denominators():
    m=calculate(dict(DATA,orders=0,returns=0,clicks=0,spend='0'))
    assert m['cac'] is None and m['roas'] is None and m['cpc'] is None
    assert m['status']=='No retained orders'

@pytest.mark.parametrize('changes',[dict(returns=11),dict(end_date='2026-09-01'),dict(spend='-1'),dict(clicks=1.5)])
def test_validation(changes):
    with pytest.raises(ValueError):Measurement.model_validate(dict(DATA,**changes))

def test_saved_and_idempotent(tmp_path):
    app=create_app(tmp_path/'metrics.db',mode='demo',worker=False)
    with TestClient(app) as c:
        a=c.post('/api/v1/performance',json=DATA,headers={'Idempotency-Key':'a'})
        assert a.status_code==201
        b=c.post('/api/v1/performance',json=DATA,headers={'Idempotency-Key':'a'})
        assert a.json()['id']==b.json()['id']
        assert c.post('/api/v1/performance',json=dict(DATA,spend='600'),headers={'Idempotency-Key':'a'}).status_code==409
        assert len(c.get('/api/v1/performance').json())==1
    with TestClient(create_app(tmp_path/'metrics.db',mode='demo',worker=False)) as c:
        assert c.get('/api/v1/performance').json()[0]['metrics']['net_contribution']=='2592.00'
