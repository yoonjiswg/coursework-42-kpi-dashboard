"""Acceptance and regression checks for the isolated v0.6 demo dataset."""
from decimal import Decimal
import sqlite3

import pytest

from app import create_app
from calculations import analyze, monthly_details
from db import init_db, insert_many, insert_missing, records, update_record, delete_record
from demo import main, seed_demo


def by_month(path):
    return {r['month']: dict(r) for r in records(path)}


def test_seed_complete_and_varied(tmp_path):
    path = tmp_path / 'demo.sqlite3'
    assert seed_demo(path) == (12, 0)
    rows = by_month(path)
    assert sorted(rows) == [f'2025-{month:02d}-01' for month in range(1, 13)]
    result = analyze(rows.values(), '2025-01-01', '2025-12-01')
    assert result['current']['complete']
    kpi = result['current']['kpi']
    assert kpi['revenue'] == 161000000
    assert kpi['profit'] == 43700000
    assert kpi['average_check'] == Decimal(161000000) / sum(r['orders'] for r in rows.values())
    details = monthly_details(rows.values(), '2025-01-01', '2025-12-01')
    assert details[0]['kpi'] == dict(revenue=10000000, profit=3000000, ros=30, average_check=500000)
    assert details[4]['kpi']['profit'] == -2000000
    assert details[5]['kpi']['revenue'] == 0
    assert details[5]['kpi']['ros'] is None
    assert details[5]['kpi']['average_check'] is None
    assert details[5]['plans']['revenue']['percent'] is None
    assert details[5]['plans']['profit']['percent'] is None
    assert details[0]['plans']['revenue']['percent'] > 100
    assert details[3]['plans']['revenue']['percent'] < 100
    assert analyze(rows.values(), '2025-07-01', '2025-12-01')['comparison'] is not None


def test_repeated_seed_preserves_changed_rows_and_ids(tmp_path):
    path = tmp_path / 'demo.sqlite3'
    seed_demo(path)
    jan = by_month(path)['2025-01-01']
    update_record(path, jan['id'], dict(jan, orders=99))
    before = by_month(path)
    assert seed_demo(path) == (0, 12)
    assert by_month(path) == before
    march = before['2025-03-01']
    delete_record(path, march['id'])
    assert seed_demo(path) == (1, 11)
    assert len(records(path)) == 12
    assert by_month(path)['2025-01-01'] == before['2025-01-01']


def test_existing_unrelated_and_working_database_preserved(tmp_path):
    demo_path = tmp_path / 'demo.sqlite3'
    working_path = tmp_path / 'dashboard.sqlite3'
    init_db(working_path)
    seed_demo(demo_path)
    row = by_month(demo_path)['2025-01-01']
    insert_many(working_path, [dict(row, revenue_kopecks=123)])
    insert_many(demo_path, [dict(row, month='2024-12-01')])
    original_working = working_path.read_bytes()
    before = by_month(demo_path)
    assert seed_demo(demo_path) == (0, 12)
    assert by_month(demo_path) == before
    assert working_path.read_bytes() == original_working


def test_insert_missing_atomic_on_invalid_row(tmp_path):
    path = tmp_path / 'demo.sqlite3'
    seed_demo(path)
    before = by_month(path)
    row = before['2025-01-01']
    with pytest.raises(sqlite3.IntegrityError):
        insert_missing(path, [
            dict(row, month='2026-01-01'),
            dict(row, month='2026-02-01', orders=-1),
        ])
    assert by_month(path) == before


def test_cli_reports_counts(tmp_path, capsys):
    path = tmp_path / 'demo.sqlite3'
    assert main([], path) == 0
    assert 'Добавлено месяцев: 12' in capsys.readouterr().out
    assert main([], path) == 0
    assert 'Добавлено месяцев: 0. Уже существует, сохранено без изменений: 12' in capsys.readouterr().out


def test_demo_mode_http_and_normal_mode_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv('SECRET_KEY', 'test-demo-' + 'x'*32)
    demo_path = tmp_path / 'demo.sqlite3'
    normal_path = tmp_path / 'dashboard.sqlite3'
    seed_demo(demo_path)
    demo = create_app(demo_path, demo_mode=True).test_client()
    normal = create_app(normal_path).test_client()
    for endpoint in ['/?start=2025-01&end=2025-12', '/data', '/detail?start=2025-01&end=2025-12']:
        resp = demo.get(endpoint)
        assert resp.status_code == 200 and 'Демонстрационный режим' in resp.text
        assert 'Демонстрационный режим' not in normal.get(endpoint).text
    assert '1 610 000,00 ₽' in demo.get('/?start=2025-01&end=2025-12').text
    assert 'Месяцев с данными: 12 из 12' in demo.get('/detail?start=2025-01&end=2025-12').text
    assert 'Нет данных' in normal.get('/data').text
    assert not records(normal_path)
