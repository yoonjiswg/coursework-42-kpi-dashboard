import io,re
import pytest
from app import create_app
from db import records
from test_data import BASE, HEADER, LINE
@pytest.fixture
def web(tmp_path,monkeypatch):
    monkeypatch.setenv('SECRET_KEY','test-only-secret-key-'+'x'*32)
    path=tmp_path/'db'; app=create_app(path); app.config['TESTING']=True
    return app.test_client(),path

def token(client,url='/data'):
    response=client.get(url); assert response.status_code==200
    return re.search(r'name="csrf_token" value="([^"]+)"',response.text).group(1)

def post(client,url,data):
    return client.post(url,data=dict(data,csrf_token=token(client)))
@pytest.mark.parametrize('url',['/','/data','/detail','/static/css/style.css','/static/js/theme.js','/data/template'])
def test_get(web,url): assert web[0].get(url).status_code==200

def test_crud(web):
    c,p=web; assert post(c,'/data',BASE).status_code==302
    rid=records(p)[0]['id']; assert post(c,'/data',BASE).status_code==400
    assert post(c,f'/data/{rid}/edit',dict(BASE,orders='0')).status_code==302
    assert records(p)[0]['orders']==0
    assert c.get(f'/data/{rid}/delete').status_code==200 and len(records(p))==1
    assert post(c,f'/data/{rid}/delete',{}).status_code==400
    assert post(c,f'/data/{rid}/delete',{'confirm':'yes'}).status_code==302 and not records(p)

def test_csrf(web):
    c,p=web; assert c.post('/data',data=BASE).status_code==400 and not records(p)

def test_invalid(web):
    c,p=web; assert post(c,'/data',dict(BASE,revenue='-1')).status_code==400 and not records(p)

def test_import(web):
    c,p=web
    def upload(text): return post(c,'/data/import',{'file':(io.BytesIO(text.encode()),'test.csv')})
    assert upload(HEADER+LINE+'bad\n').status_code==400 and not records(p)
    assert upload(HEADER+LINE).status_code==302 and len(records(p))==1
    assert upload(HEADER+LINE).status_code==400 and len(records(p))==1

def test_dashboard_invalid(web):
    assert web[0].get('/?start=2025-01&end=2026-01').status_code==400

def test_dashboard_data(web):
    c,p=web
    assert post(c,'/data',dict(BASE,month='2025-01',revenue='100000',expenses='70000',orders='20')).status_code==302
    response=c.get('/?start=2025-01&end=2025-01')
    assert response.status_code==200
    assert '30 000,00 ₽' in response.text and '5 000,00 ₽' in response.text
    assert 'Нет данных за месяцы: Февраль 2025' in c.get('/?start=2025-01&end=2025-02').text
