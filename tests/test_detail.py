"""Regression and acceptance tests for the monthly detail in version 0.5."""
from datetime import datetime, timezone, timedelta
from decimal import Decimal
import pytest
from app import create_app
from db import insert_many, records
from detail import build_detail
from dashboard import display


def row(month, revenue=10000000, expenses=7000000, orders=20, clients=15,
        revenue_plan=9500000, profit_plan=2500000):
    return dict(month=month, revenue_kopecks=revenue, expenses_kopecks=expenses,
                orders=orders, clients=clients, revenue_plan_kopecks=revenue_plan,
                profit_plan_kopecks=profit_plan)


@pytest.fixture
def web(tmp_path, monkeypatch):
    monkeypatch.setenv('SECRET_KEY', 'detail-test-key-' + 'x'*32)
    path = tmp_path / 'detail.sqlite3'
    app = create_app(path)
    app.config['TESTING'] = True
    return app.test_client(), path


def test_default_latest():
    detail = build_detail([row('2025-03-01'), row('2025-01-01')])
    assert detail['start'] == detail['end'] == '2025-03'


def test_empty_default():
    detail = build_detail([])
    now = datetime.now(timezone(timedelta(hours=3))).strftime('%Y-%m')
    assert detail['start'] == detail['end'] == now
    assert detail['missing'] == [now]


def test_chronological_order_and_gap():
    detail = build_detail([row('2025-03-01'), row('2025-01-01')], '2025-01', '2025-03')
    jan, feb, mar = detail['details']
    assert [item['month'] for item in (jan, feb, mar)] == ['2025-01-01', '2025-02-01', '2025-03-01']
    assert detail['missing'] == ['2025-02']
    assert jan['complete'] and mar['complete']
    assert not feb['complete']
    assert all(feb[key] is None for key in ('kpi', 'plans', 'orders', 'expenses', 'clients'))


def test_acceptance_values():
    item = build_detail([row('2025-01-01')])['details'][0]
    assert item['kpi'] == dict(revenue=10000000, profit=3000000, ros=30, average_check=500000)
    assert item['expenses'] == 7000000 and item['orders'] == 20 and item['clients'] == 15
    assert item['plans']['revenue']['deviation'] == 500000
    assert item['plans']['profit']['percent'] == 120


def test_zero_is_not_missing():
    item = build_detail([row('2025-01-01', 0, 2000000, 0, 0, 0, -1000000)])['details'][0]
    assert item['complete'] and item['orders'] == item['clients'] == item['kpi']['revenue'] == 0
    assert item['kpi']['profit'] == -2000000
    assert item['kpi']['ros'] is None and item['kpi']['average_check'] is None
    assert item['plans']['revenue']['percent'] is None
    assert item['plans']['profit']['deviation'] == -1000000
    assert item['plans']['profit']['percent'] is None


def test_loss_positive_plan():
    item = build_detail([row('2025-01-01', 8000000, 10000000, 16, 12, 12000000, 3000000)])['details'][0]
    assert item['kpi']['profit'] == -2000000 and item['kpi']['ros'] == -25
    assert item['plans']['profit']['percent'] == Decimal(-2000000)*100/Decimal(3000000)


@pytest.mark.parametrize('plan', [0, -100000])
def test_nonpositive_plan_absolute_only(plan):
    item = build_detail([row('2025-01-01', revenue_plan=plan, profit_plan=plan)])['details'][0]
    for key in ('revenue', 'profit'):
        actual = item['kpi'][key]
        assert item['plans'][key] == dict(actual=actual, plan=plan, deviation=actual-plan, percent=None)


def test_decimal_display():
    item = build_detail([row('2025-01-01', 100, 0, 3)])['details'][0]
    assert item['kpi']['average_check'] == Decimal(100)/3
    assert display(item['kpi']['average_check'], 'average_check') == '0,33 ₽'
    assert display(Decimal('123.456'), 'ros') == '123,46%'


def test_clients_only_per_month_and_filter():
    detail = build_detail([row('2025-01-01', clients=15), row('2025-02-01', clients=18),
                           row('2025-03-01', clients=99)], '2025-01', '2025-02')
    assert [item['clients'] for item in detail['details']] == [15, 18]
    assert 'clients' not in detail and 'total' not in detail


def test_twelve_months_cross_year():
    detail = build_detail([], '2024-07', '2025-06')
    assert len(detail['details']) == 12
    assert len(detail['missing']) == 12


@pytest.mark.parametrize('start,end', [('2025-03','2025-01'), ('2025-01','2026-01'),
    ('bad','2025-01'), ('2025-13','2025-13'), ('2025-1','2025-01'),
    ('','2025-01'), ('0000-01','0000-01')])
def test_invalid_period(start,end):
    with pytest.raises(ValueError):
        build_detail([], start, end)


def test_detail_http_tables(web):
    client, path = web
    insert_many(path, [row('2025-03-01'), row('2025-01-01')])
    html = client.get('/detail?start=2025-01&end=2025-03')
    assert html.status_code == 200
    assert '30 000,00 ₽' in html.text and '5 000,00 ₽' in html.text and '30,00%' in html.text
    for panel in ('kpi','volume','plan'):
        assert f'id="panel-{panel}"' in html.text
    assert html.text.count('class="detail-missing">Нет данных') == 3
    assert 'Месяцев с данными: 2 из 3' in html.text
    assert html.text.index('data-month="2025-01"') < html.text.index('data-month="2025-02"') < html.text.index('data-month="2025-03"')
    assert 'href="/?start=2025-01&amp;end=2025-03"' in html.text
    assert 'aria-current="page">Детализация' in html.text


def test_detail_http_zero(web):
    client, path = web
    insert_many(path, [row('2025-10-01', 0, 2000000, 0, 0, 0, -1000000)])
    html = client.get('/detail').text
    assert html.count('Не определено') == 4
    assert html.count('<td>0</td>') == 2
    assert '-20 000,00 ₽' in html and '-10 000,00 ₽' in html
    assert 'class="detail-missing"' not in html


def test_invalid_http_escaped_and_no_table(web):
    client, _ = web
    response = client.get('/detail', query_string={'start':'<script>alert(1)</script>', 'end':'2025-01'})
    assert response.status_code == 400
    assert '<script>alert(1)</script>' not in response.text
    assert 'role="alert"' in response.text and 'id="panel-kpi"' not in response.text


def test_empty_http(web):
    client, _ = web
    response = client.get('/detail?start=2025-01&end=2025-02')
    assert response.status_code == 200
    assert 'Месяцев с данными: 0 из 2' in response.text
    assert response.text.count('class="detail-missing">Нет данных') == 6


def test_detail_read_only_and_reflects_database_changes(web):
    client, path = web
    insert_many(path, [row('2025-01-01')])
    before = [dict(record) for record in records(path)]
    assert client.get('/detail').status_code == 200
    assert client.post('/detail').status_code in (400,405)
    assert [dict(record) for record in records(path)] == before
    insert_many(path, [row('2025-02-01', revenue=20000000)])
    assert '200 000,00 ₽' in client.get('/detail').text


def test_detail_static_script(web):
    response = web[0].get('/static/js/detail.js')
    assert response.status_code == 200
    assert 'aria-selected' in response.text
