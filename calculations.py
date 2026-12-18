"""Pure KPI calculations; monetary values are in kopecks, ratios in percent."""
from datetime import date
from decimal import Decimal


def shift_month(month, offset):
    d = date.fromisoformat(month)
    if d.day != 1:
        raise ValueError('Ожидается первый день месяца.')
    year, m = divmod(d.year * 12 + d.month - 1 + offset, 12)
    return date(year, m + 1, 1).isoformat()


def months(start, end):
    a, b = date.fromisoformat(start), date.fromisoformat(end)
    n = (b.year-a.year)*12+b.month-a.month+1
    if a.day != 1 or b.day != 1 or not 1 <= n <= 12:
        raise ValueError('Выберите от 1 до 12 последовательных месяцев.')
    return [shift_month(start, i) for i in range(n)]


def ratio(numerator, denominator, scale=1):
    return Decimal(numerator)*scale/Decimal(denominator) if denominator else None


def plan_fact(actual, plan):
    return {'actual': actual, 'plan': plan, 'deviation': actual-plan,
            'percent': ratio(actual, plan, 100) if plan > 0 else None}


def summarize(rows, start, end):
    expected = months(start, end)
    index = {r['month']: r for r in rows}
    missing = [m for m in expected if m not in index]
    result = {'months': expected, 'missing': missing, 'complete': not missing, 'kpi': None, 'plans': None}
    if missing:
        return result
    selected = [index[m] for m in expected]
    revenue, expenses, orders, rp, pp = (sum(r[k] for r in selected) for k in ('revenue_kopecks','expenses_kopecks','orders','revenue_plan_kopecks','profit_plan_kopecks'))
    profit = revenue-expenses
    result['kpi'] = {'revenue': revenue, 'profit': profit, 'ros': ratio(profit,revenue,100), 'average_check': ratio(revenue,orders)}
    result['plans'] = {'revenue': plan_fact(revenue,rp), 'profit': plan_fact(profit,pp)}
    return result


def analyze(rows, start, end):
    rows = list(rows)
    current = summarize(rows,start,end)
    n = len(current['months'])
    previous = summarize(rows,shift_month(start,-n),shift_month(start,-1))
    comparison = None
    if current['complete'] and previous['complete']:
        comparison = {}
        for key, value in current['kpi'].items():
            old = previous['kpi'][key]
            delta = value-old if value is not None and old is not None else None
            comparison[key] = {'absolute': delta, 'percent': ratio(delta,old,100) if delta is not None and old > 0 and key != 'ros' else None}
    return {'current': current, 'previous': previous, 'comparison': comparison}


def monthly_details(rows,start,end):
    index = {r['month']:r for r in rows}
    return [{'month':m, 'clients':index[m]['clients'] if m in index else None, **summarize(index.values(),m,m)} for m in months(start,end)]
