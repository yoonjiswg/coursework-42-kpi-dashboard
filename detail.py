"""Read-only monthly detail using the shared calculation engine."""
from calculations import monthly_details
from period import resolve_period


def build_detail(rows, start=None, end=None):
    rows = list(rows)
    start, end = resolve_period(rows, start, end)
    index = {row['month']: row for row in rows}
    details = monthly_details(rows, start + '-01', end + '-01')
    for item in details:
        record = index.get(item['month'])
        # Preserve the distinction between an absent record and a genuine zero.
        item['expenses'] = record['expenses_kopecks'] if record is not None else None
        item['orders'] = record['orders'] if record is not None else None
    return {
        'start': start, 'end': end, 'details': details,
        'missing': [item['month'][:7] for item in details if not item['complete']],
    }
