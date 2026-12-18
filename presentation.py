"""Presentation-only formatting; ISO dates and numeric exports stay unchanged."""
from decimal import Decimal

MONTHS = ('январь','февраль','март','апрель','май','июнь','июль','август','сентябрь','октябрь','ноябрь','декабрь')

def month_label(value):
    return f'{MONTHS[int(value[5:7])-1].capitalize()} {value[:4]}'

def month_list(values):
    return ', '.join(map(month_label, values))

def axis_ticks(low, high, key):
    from dashboard import display
    span = high-low
    if not span:
        return [dict(y='25', label=display(low,key))]
    return [dict(y=str(25+45*i), label=display(high-span*Decimal(i)/4,key)) for i in range(5)]

SHORT_MONTHS = ('Янв.','Фев.','Мар.','Апр.','Май','Июн.','Июл.','Авг.','Сен.','Окт.','Ноя.','Дек.')
def short_month(value):
    return f'{SHORT_MONTHS[int(value[5:7])-1]} {value[:4]}'
