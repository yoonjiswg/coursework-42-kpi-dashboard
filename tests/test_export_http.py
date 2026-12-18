import pytest
from app import create_app
from demo import seed_demo
from db import records
from csv_import import parse_csv


def test_downloads(tmp_path,monkeypatch):
    monkeypatch.setenv('SECRET_KEY','x'*40)
    path=tmp_path/'demo.sqlite3'; seed_demo(path)
    before=records(path)
    client=create_app(path,demo_mode=True).test_client()
    for url,name in [('/data/export','data_all.csv'),('/dashboard/export?start=2025-01&end=2025-03','analytics_2025-01_2025-03.csv'),('/detail/export?start=2025-01&end=2025-03','detail_2025-01_2025-03.csv')]:
        response=client.get(url)
        assert response.status_code==200 and response.mimetype=='text/csv'
        assert name in response.headers['Content-Disposition'] and 'attachment' in response.headers['Content-Disposition']
        assert response.data.startswith(b'\xef\xbb\xbf')
    assert records(path)==before
    for url in ['/dashboard/export','/detail/export']:
        assert client.get(url+'?start=bad&end=2025-01').status_code==400
    normal=create_app(tmp_path/'normal.sqlite3').test_client()
    assert parse_csv(normal.get('/data/export').data)[0]==[]
    for url,link in [('/data','/data/export'),('/?start=2025-01&end=2025-01','/dashboard/export'),('/detail?start=2025-01&end=2025-01','/detail/export')]:
        assert link in client.get(url).text


def test_xlsx_downloads(tmp_path,monkeypatch):
    import io
    from openpyxl import load_workbook
    monkeypatch.setenv('SECRET_KEY','x'*40)
    path=tmp_path/'demo.sqlite3'; seed_demo(path)
    before=records(path)
    client=create_app(path,demo_mode=True).test_client()
    for url in ['/data/export.xlsx','/dashboard/export.xlsx?start=2025-01&end=2025-03','/detail/export.xlsx?start=2025-01&end=2025-03']:
        response=client.get(url)
        assert response.status_code==200 and response.mimetype=='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        assert '.xlsx' in response.headers['Content-Disposition']
        assert load_workbook(io.BytesIO(response.data)).active.max_row>1
    assert records(path)==before
    for url in ['/dashboard/export.xlsx','/detail/export.xlsx']:
        assert client.get(url+'?start=bad&end=2025-01').status_code==400
    normal=create_app(tmp_path/'normal.sqlite3').test_client()
    assert load_workbook(io.BytesIO(normal.get('/data/export.xlsx').data)).active.max_row==1
    for url,link in [('/data','/data/export.xlsx'),('/?start=2025-01&end=2025-01','/dashboard/export.xlsx'),('/detail?start=2025-01&end=2025-01','/detail/export.xlsx')]:
        assert link in client.get(url).text
