"""Read-only CSV reports. Empty numeric cells mean unavailable, never zero."""
import csv
import io
from decimal import Decimal
from validation import FIELDS, COLUMNS
from period import resolve_period
from calculations import analyze
from detail import build_detail


def number(value, money=False):
    if value is None:
        return ''
    return format(Decimal(value) / (100 if money else 1), '.2f')


def encode(header, rows, delimiter=','):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, delimiter=delimiter)
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8-sig')


def raw_report(rows):
    return encode(FIELDS, ([number(r[c], True) if c.endswith('_kopecks') else r[c] for c in COLUMNS] for r in sorted(rows, key=lambda r:r['month'])))


def plan_cells(plan):
    return [number(plan.get(k), k != 'percent') for k in ('plan','actual','deviation','percent')]


def analytics_report(rows, start=None, end=None):
    start,end = resolve_period(rows,start,end)
    try:
        result = analyze(rows,start+'-01',end+'-01')
    except (ValueError, OverflowError):
        raise ValueError('Недоступные календарные границы периода.') from None
    cur,prev = result['current'],result['previous']
    output=[]
    for key,label in [('revenue','Выручка, руб.'),('profit','Прибыль, руб.'),('ros','ROS, %'),('average_check','Средний чек, руб.')]:
        monetary=key!='ros'
        comp=(result['comparison'] or {}).get(key,{})
        plan=(cur['plans'] or {}).get(key,{})
        output.append([label,start,end,prev['months'][0][:7],prev['months'][-1][:7], 'Полный' if cur['complete'] else 'Нет данных', ', '.join(cur['missing']), 'Полный' if prev['complete'] else 'Нет данных', ', '.join(prev['missing']),number((cur['kpi'] or {}).get(key),monetary),number((prev['kpi'] or {}).get(key),monetary),number(comp.get('absolute'),monetary),number(comp.get('percent')), *plan_cells(plan)])
    return start,end,encode(['Показатель','Начало','Конец','Предыдущий: начало','Предыдущий: конец','Текущий период','Пропуски текущего','Предыдущий период','Пропуски предыдущего','Текущее значение','Предыдущее значение','Изменение (руб. или п.п.)','Изменение, %','План, руб.','Факт, руб.','Отклонение, руб.','Выполнение, %'],output,';')


def detail_report(rows,start=None,end=None):
    context=build_detail(rows,start,end)
    output=[]
    for d in context['details']:
        k=d['kpi'] or {}; p=d['plans'] or {}
        output.append([d['month'][:7], 'Есть данные' if d['complete'] else 'Нет данных',number(k.get('revenue'),True),number(d['expenses'],True),number(k.get('profit'),True),number(k.get('ros')),number(k.get('average_check'),True),d['orders'],d['clients'],*plan_cells(p.get('revenue',{})),*plan_cells(p.get('profit',{}))])
    header=['Месяц','Статус','Выручка, руб.','Расходы, руб.','Прибыль, руб.','ROS, %','Средний чек, руб.','Заказы','Клиенты']
    for label in ('Выручка','Прибыль'):
        header.extend(f'{label}: {suffix}' for suffix in ('план, руб.','факт, руб.','отклонение, руб.','выполнение, %'))
    return context['start'],context['end'],encode(header,output,';')
