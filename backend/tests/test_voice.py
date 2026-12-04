import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app import voice

BODY=dict(product='Kitchen organiser',text='Adhesive came loose.\nDimensions are unclear.\nEasy to assemble.')

def test_csv_and_dedup():
    rows=voice.parse(voice.Input(product='Organiser',format='csv',text='review,rating\n"Useful, sturdy",5\n"Small\nsize",3\nEasy assembly,5\nEasy assembly,5'))
    assert len(rows)==3 and rows[1]['text']=='Small\nsize'
    with pytest.raises(ValueError):voice.parse(voice.Input(product='Organiser',format='csv',text='wrong\nNo review header'))
    with pytest.raises(ValueError):voice.parse(voice.Input(product='Organiser',text='same review\nsame review\nsame review'))

def test_evidence_validation(monkeypatch):
    report=dict(product='Organiser',language='English',reviews=[dict(id='R1',text='Good')])
    finding=dict(category='Complaint',title='Issue',explanation='Issue described',review_ids=['R9'],supplier_check='Check quality')
    monkeypatch.setattr(voice.groq_provider,'generate',lambda *args: (dict(summary='Summary',findings=[finding]),{}))
    with pytest.raises(voice.groq_provider.ResearchError):voice.analyse(report,'live')
    finding['review_ids']=['R1','R1']
    assert voice.analyse(report,'live')['result']['findings'][0]['count']==1

def test_queue_and_launch_handoff(tmp_path):
    app=create_app(tmp_path/'app.db',mode='demo',worker=False)
    with TestClient(app) as c:
        a=c.post('/api/v1/voice',json=BODY,headers={'Idempotency-Key':'v'})
        assert a.status_code==202
        vid=a.json()['id']
        assert c.post('/api/v1/voice',json=BODY,headers={'Idempotency-Key':'v'}).json()['id']==vid
        assert c.post('/api/v1/voice',json=dict(BODY,product='Other product'),headers={'Idempotency-Key':'v'}).status_code==409
        app.state.process_one()
        item=c.get('/api/v1/voice').json()[0]
        assert item['status']=='SUCCEEDED'
        lid=c.post('/api/v1/launches',json=dict(product='Organiser',launch_date='2027-12-01'),headers={'Idempotency-Key':'l'}).json()['id']
        for _ in range(2):
            result=c.post(f'/api/v1/voice/{vid}/launch-check',json=dict(launch_id=lid,finding_index=0))
            assert result.status_code==200 and len(result.json()['tasks'])==10
        assert c.post(f'/api/v1/voice/{vid}/launch-check',json=dict(launch_id=lid,finding_index=99)).status_code==409

def test_failure_and_retry(tmp_path,monkeypatch):
    app=create_app(tmp_path/'app.db',mode='demo',worker=False)
    original=voice.analyse
    def fail(*args):raise RuntimeError('private provider details')
    with TestClient(app) as c:
        vid=c.post('/api/v1/voice',json=BODY,headers={'Idempotency-Key':'v'}).json()['id']
        monkeypatch.setattr(voice,'analyse',fail);app.state.process_one()
        item=c.get('/api/v1/voice').json()[0]
        assert item['status']=='FAILED' and 'private' not in item['error']
        monkeypatch.setattr(voice,'analyse',original)
        assert c.post(f'/api/v1/voice/{vid}/retry').status_code==202
        app.state.process_one()
        assert c.get('/api/v1/voice').json()[0]['status']=='SUCCEEDED'
