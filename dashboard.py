from decimal import Decimal
from calculations import analyze, monthly_details, shift_month
from period import resolve_period
from presentation import axis_ticks, short_month

METRICS = [('revenue','Выручка'),('profit','Операционная прибыль'),('ros','Рентабельность продаж'),('average_check','Средний чек')]

def display(value, key, signed=False):
    if value is None: return 'Не определено'
    number = Decimal(value) if key == 'ros' else Decimal(value)/100
    return format(number, '+,.2f' if signed else ',.2f').replace(',', ' ').replace('.', ',') + ('%' if key == 'ros' else ' ₽')

def build_dashboard(rows, start=None, end=None):
    start, end = resolve_period(rows, start, end)
    try:
        result = analyze(rows,start+'-01',end+'-01')
        details = monthly_details(rows,start+'-01',end+'-01')
    except (ValueError, OverflowError):
        raise ValueError('Выберите корректный период от 1 до 12 месяцев с доступными календарными границами.') from None
    latest = resolve_period(rows)[1]
    presets = []
    for count, label in [(1,'Месяц'),(3,'Квартал'),(6,'Полугодие'),(12,'Год')]:
        try:
            first = shift_month(latest+'-01',1-count)
            shift_month(first,-count)
        except (ValueError, OverflowError):
            continue
        presets.append(dict(label=label,start=first[:7],end=latest))
    previous_details = monthly_details(rows,result['previous']['months'][0],result['previous']['months'][-1]) if result['comparison'] is not None else []
    charts = {}
    for key,label in METRICS:
        values = [d['kpi'][key] if d['complete'] else None for d in details]
        old_values = [d['kpi'][key] for d in previous_details]
        present = [Decimal(v) for v in values+old_values if v is not None]
        low, high = min([Decimal(0)]+present), max([Decimal(0)]+present)
        span = high-low or Decimal(1)
        points=[]; segments=[]; segment=[]
        for i,(d,v) in enumerate(zip(details,values)):
            x=180+Decimal(540)*i/max(1,len(details)-1) if len(details)>1 else Decimal(450)
            y=Decimal(25)+Decimal(180)*(high-Decimal(v))/span if v is not None else None
            point=dict(x=str(round(x,2)),y=str(round(y,2)) if y is not None else None,month=d['month'][:7],label=display(v,key) if d['complete'] else 'Нет данных')
            points.append(point)
            if y is None:
                if segment: segments.append(' '.join(segment)); segment=[]
            else: segment.append(point['x']+','+point['y'])
        if segment: segments.append(' '.join(segment))
        old_points=[]; old_segments=[]; segment=[]
        for p,d,v in zip(points,previous_details,old_values):
            y = str(round(Decimal(25)+Decimal(180)*(high-Decimal(v))/span,2)) if v is not None else None
            old_points.append(dict(x=p['x'],y=y,month=d['month'][:7],label=display(v,key)))
            if y is None:
                if segment: old_segments.append(' '.join(segment)); segment=[]
            else: segment.append(p['x']+','+y)
        if segment: old_segments.append(' '.join(segment))
        pairs=[]
        for i,p in enumerate(points):
            old=old_points[i] if old_points else None
            v=values[i]; ov=old_values[i] if old else None
            delta=v-ov if v is not None and ov is not None else None
            pairs.append(dict(current=p, previous=old, change=(display(delta,key,True).replace('%','')+' п. п.' if key=='ros' else display(delta,key,True)) if delta is not None else '—', direction='up' if delta is not None and delta>0 else 'down' if delta is not None and delta<0 else 'neutral'))
        for p in points+old_points: p['short']=short_month(p['month'])
        charts[key]=dict(pairs=pairs,ticks=axis_ticks(low,high,key),old_points=old_points,old_segments=old_segments,points=points,segments=segments,low=display(low,key),high=display(high,key),zero=str(round(25+180*high/span,2)))
    bars = {}
    if result['current']['complete']:
        for key,p in result['current']['plans'].items():
            low=min(0,p['plan'],p['actual']); high=max(0,p['plan'],p['actual'])
            span=Decimal(high-low or 1)
            def position(v): return Decimal(120)+Decimal(380)*(Decimal(v)-low)/span
            zero=position(0)
            bars[key]=dict(zero=str(round(zero,2)), items=[dict(label=label,value=display(v,key),x=str(round(min(zero,position(v)),2)),width=str(round(abs(position(v)-zero),2)),kind=kind) for label,v,kind in [('План',p['plan'],'plan'),('Факт',p['actual'],'actual')]])
    return dict(start=start,end=end,result=result,charts=charts,metrics=METRICS,presets=presets,bars=bars)
