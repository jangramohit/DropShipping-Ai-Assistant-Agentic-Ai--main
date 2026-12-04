from fastapi.testclient import TestClient
from app.main import create_app

def test_launch_dates_persistence_and_task_updates(tmp_path):
    path=tmp_path/'app.db'
    with TestClient(create_app(path,mode='demo',worker=False)) as c:
        body={'product':'Cotton tote','launch_date':'2026-11-01'}
        a=c.post('/api/v1/launches',json=body,headers={'Idempotency-Key':'a'})
        assert a.status_code==201
        item=a.json(); lid=item['id']
        assert len(item['tasks'])==9
        assert item['tasks'][0]['due_date']=='2026-10-18'
        assert c.post('/api/v1/launches',json=body,headers={'Idempotency-Key':'a'}).json()['id']==lid
        assert c.post('/api/v1/launches',json=dict(body,product='Other product'),headers={'Idempotency-Key':'a'}).status_code==409
        result=c.post(f'/api/v1/launches/{lid}/tasks/sample',json={'status':'blocked','notes':'Waiting on supplier'})
        assert result.json()['tasks'][0]['status']=='blocked'
        assert c.post(f'/api/v1/launches/{lid}/tasks/sample',json={'status':'invalid'}).status_code==422
        assert c.post(f'/api/v1/launches/{lid}/tasks/missing',json={'status':'done'}).status_code==404
    with TestClient(create_app(path,mode='demo',worker=False)) as c:
        assert c.get('/api/v1/launches').json()[0]['tasks'][0]['notes']=='Waiting on supplier'
