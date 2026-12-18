from decimal import Decimal
from presentation import month_label, month_list, axis_ticks
from dashboard import build_dashboard
from test_dashboard import row

def test_month_labels():
    assert month_label('2025-02-01') == 'Февраль 2025'
    assert month_list(['2025-12','2026-01']) == 'Декабрь 2025, Январь 2026'

def test_axis_ticks():
    ticks=axis_ticks(Decimal(-100),Decimal(300),'revenue')
    assert len(ticks)==5 and ticks[0]['label']=='3,00 ₽' and ticks[-1]['label']=='-1,00 ₽'
    assert [t['y'] for t in ticks]==['25','70','115','160','205']

def test_zero_axis():
    assert axis_ticks(Decimal(0),Decimal(0),'ros') == [{'y':'25','label':'0,00%'}]

def test_chart_points_within_axis():
    d=build_dashboard([row('2025-01-01'),row('2025-02-01')],'2025-01','2025-02')
    c=d['charts']['revenue']
    assert c['points'][0]['x']=='180.00' and c['points'][-1]['x']=='720.00'
    assert len(c['ticks'])==5

def test_short_month_and_pairs():
    from presentation import short_month
    assert short_month('2025-01') == 'Янв. 2025'
    d=build_dashboard([row('2025-01-01'),row('2025-02-01')],'2025-02','2025-02')
    p=d['charts']['revenue']['pairs'][0]
    assert p['current']['short']=='Фев. 2025' and p['previous']['short']=='Янв. 2025'
    assert p['direction']=='neutral'

def test_pairs_without_previous():
    d=build_dashboard([row('2025-01-01')],'2025-01','2025-01')
    p=d['charts']['ros']['pairs'][0]
    assert p['previous'] is None and p['change']=='—'
