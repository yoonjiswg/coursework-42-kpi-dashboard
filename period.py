"""Common period selection for the overview and monthly detail."""
from datetime import datetime, timezone, timedelta
import re
from calculations import months


def resolve_period(rows, start=None, end=None):
    latest = max(
        (row['month'] for row in rows),
        default=datetime.now(timezone(timedelta(hours=3))).date().replace(day=1).isoformat(),
    )[:7]
    start = latest if start is None else start
    end = latest if end is None else end
    if not all(re.fullmatch(r'[0-9]{4}-[0-9]{2}', value) for value in (start, end)):
        raise ValueError('Укажите оба месяца в формате ГГГГ-ММ.')
    try:
        months(start + '-01', end + '-01')
    except (ValueError, OverflowError):
        raise ValueError('Выберите корректный период от 1 до 12 месяцев.') from None
    return start, end
