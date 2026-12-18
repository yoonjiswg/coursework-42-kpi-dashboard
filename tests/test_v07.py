from dashboard import build_dashboard
from test_dashboard import row

def test_presets():
    d=build_dashboard([row('2025-12-01')])
    assert [p['start'] for p in d['presets']]==['2025-12','2025-10','2025-07','2025-01']
    assert all(p['end']=='2025-12' for p in d['presets'])

def test_comparison_aligned():
    a=row('2025-01-01'); b=row('2025-02-01'); a['revenue_kopecks']*=2
    d=build_dashboard([a,b],'2025-02','2025-02')
    c=d['charts']['revenue']; assert c['old_points'][0]['month']=='2025-01'
    assert c['old_points'][0]['x']==c['points'][0]['x']
    assert float(c['old_points'][0]['y'])<float(c['points'][0]['y'])

def test_no_comparison_with_gap():
    d=build_dashboard([row('2025-01-01'),row('2025-03-01')],'2025-03','2025-03')
    assert not d['charts']['revenue']['old_points']

def test_negative_plan_bars():
    r=row('2025-01-01'); r['profit_plan_kopecks']=-1000000
    d=build_dashboard([r]); b=d['bars']['profit']; p,a=b['items']
    assert float(p['x'])<float(b['zero'])==float(a['x'])
    assert d['result']['current']['plans']['profit']['percent'] is None

def test_zero_bar():
    r=row('2025-01-01'); r['revenue_plan_kopecks']=0
    assert build_dashboard([r])['bars']['revenue']['items'][0]['width']=='0.00'

def test_missing_bars():
    assert not build_dashboard([],'2025-01','2025-01')['bars']
