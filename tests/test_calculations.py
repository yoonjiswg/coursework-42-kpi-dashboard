from decimal import Decimal
import pytest
from calculations import analyze, summarize, months, monthly_details, plan_fact


def row(m,r=10000000,e=7000000,o=20,p=9500000,pp=2500000):
    return dict(month=m,revenue_kopecks=r,expenses_kopecks=e,orders=o,clients=15,revenue_plan_kopecks=p,profit_plan_kopecks=pp)


def test_acceptance():
    k=summarize([row('2025-01-01')],'2025-01-01','2025-01-01')['kpi']
    assert k==dict(revenue=10000000,profit=3000000,ros=30,average_check=500000)


def test_weighted():
    k=summarize([row('2025-02-01',90000,0,3),row('2025-01-01',10000,0,1)],'2025-01-01','2025-02-01')['kpi']
    assert k['average_check']==25000


def test_weighted_ros():
    k=summarize([row('2025-01-01',100,0),row('2025-02-01',900,900)],'2025-01-01','2025-02-01')['kpi']
    assert k['ros']==10


def test_missing():
    s=summarize([row('2025-01-01'),row('2025-03-01')],'2025-01-01','2025-03-01')
    assert s['missing']==['2025-02-01'] and s['kpi'] is None and s['plans'] is None


def test_zero():
    k=summarize([row('2025-01-01',0,100,0)],'2025-01-01','2025-01-01')['kpi']
    assert k['profit']==-100 and k['ros'] is None and k['average_check'] is None

@pytest.mark.parametrize('p',[0,-100])
def test_nonpositive_plan(p):
    assert plan_fact(100,p)['percent'] is None and plan_fact(100,p)['deviation']==100-p


def test_positive_plan():
    assert plan_fact(120,100)['percent']==120


def test_comparison():
    a=analyze([row('2024-12-01',100,50,1),row('2025-01-01',200,50,1)],'2025-01-01','2025-01-01')
    assert a['previous']['months']==['2024-12-01']
    assert a['comparison']['revenue']=={'absolute':100,'percent':100}
    assert a['comparison']['ros']=={'absolute':25,'percent':None}


def test_missing_previous():
    assert analyze([row('2025-01-01')],'2025-01-01','2025-01-01')['comparison'] is None


def test_missing_current():
    assert analyze([row('2024-12-01')],'2025-01-01','2025-01-01')['comparison'] is None


def test_details():
    d=monthly_details([row('2025-03-01'),row('2025-01-01')],'2025-01-01','2025-03-01')
    assert [x['clients'] for x in d]==[15,None,15]
    assert d[1]['kpi'] is None

@pytest.mark.parametrize('start,end',[('2025-02-01','2025-01-01'),('2025-01-01','2026-01-01'),('2025-01-02','2025-02-01')])
def test_invalid_period(start,end):
    with pytest.raises(ValueError): months(start,end)


def test_precision():
    k=summarize([row('2025-01-01',100,0,3)],'2025-01-01','2025-01-01')['kpi']
    assert k['average_check']==Decimal(100)/3


def test_twelve_months():
    assert len(months('2024-07-01','2025-06-01'))==12
