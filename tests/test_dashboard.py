import pytest
from dashboard import build_dashboard
from calculations import shift_month

def row(m):
    return dict(month=m,revenue_kopecks=10000000,expenses_kopecks=7000000,orders=20,clients=15,revenue_plan_kopecks=9500000,profit_plan_kopecks=2500000)

def test_default():
    assert build_dashboard([row('2025-03-01')])['start']=='2025-03'

def test_gap():
    d=build_dashboard([row('2025-01-01'),row('2025-03-01')],'2025-01','2025-03')
    assert not d['result']['current']['complete']
    assert len(d['charts']['revenue']['segments'])==2
    assert d['charts']['revenue']['points'][1]['label']=='Нет данных'

@pytest.mark.parametrize('start,end',[('2025-03','2025-01'),('2025-01','2026-01'),('bad','2025-01'),('0001-01','0001-01')])
def test_invalid(start,end):
    with pytest.raises(ValueError): build_dashboard([],start,end)

def test_complete():
    d=build_dashboard([row('2025-01-01')],'2025-01','2025-01')
    assert d['result']['current']['kpi']['profit']==3000000
    assert d['charts']['ros']['points'][0]['label']=='30,00%'
