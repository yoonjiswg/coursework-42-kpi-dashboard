import csv
import io
from validation import FIELDS, validate

def parse_csv(content, existing=()):
    rows, errors = [], []
    seen = set(existing)
    try:
        reader = csv.reader(io.StringIO(content.decode('utf-8-sig'), newline=''), strict=True)
        if next(reader, None) != list(FIELDS): return [], ['Строка 1: заголовки не соответствуют шаблону.']
        for cells in reader:
            line = reader.line_num
            if len(cells) != len(FIELDS):
                errors.append(f'Строка {line}: требуется 7 полей.'); continue
            row, invalid = validate(dict(zip(FIELDS,cells)))
            if invalid:
                errors.extend(f'Строка {line}, {key}: {message}' for key,message in invalid.items()); continue
            if row['month'] in seen:
                errors.append(f'Строка {line}: месяц {row["month"][:7]} уже существует.'); continue
            seen.add(row['month']); rows.append(row)
    except (UnicodeError,csv.Error): return [], ['Некорректный CSV или кодировка. Используйте UTF-8.']
    if not rows and not errors: errors.append('Файл не содержит записей.')
    return ([] if errors else rows), errors
