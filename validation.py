import re
from datetime import date
from decimal import Decimal

FIELDS = ('month','revenue','expenses','orders','clients','revenue_plan','profit_plan')
COLUMNS = ('month','revenue_kopecks','expenses_kopecks','orders','clients','revenue_plan_kopecks','profit_plan_kopecks')
LIMIT = 2**63-1

def validate(values):
    result, errors = {}, {}
    for field, column in zip(FIELDS, COLUMNS):
        raw = str(values.get(field, '') or '').strip()
        try:
            if field == 'month':
                if re.fullmatch(r'\d{4}-\d{2}', raw): raw += '-01'
                if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-01', raw): raise ValueError('Укажите месяц в формате ГГГГ-ММ.')
                value = date.fromisoformat(raw).isoformat()
            elif field in ('orders','clients'):
                if not re.fullmatch(r'[0-9]{1,19}', raw): raise ValueError('Введите целое неотрицательное число.')
                value = int(raw)
            else:
                if not re.fullmatch(r'-?[0-9]{1,19}(?:[.,][0-9]{1,2})?', raw): raise ValueError('Введите сумму с точностью до двух знаков после запятой.')
                value = int(Decimal(raw.replace(',','.')) * 100)
                if field in ('revenue','expenses') and value < 0: raise ValueError('Сумма не может быть отрицательной.')
            if field != 'month' and not -LIMIT-1 <= value <= LIMIT: raise ValueError('Значение слишком велико.')
            result[column] = value
        except ValueError as exc:
            errors[field] = str(exc) if field != 'month' else 'Укажите корректный месяц (ГГГГ-ММ).'
    return result, errors

def money(value):
    return f'{Decimal(value)/100:.2f}'
