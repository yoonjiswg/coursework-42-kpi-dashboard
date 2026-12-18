"""Load fictional educational data into an isolated demonstration database."""
import argparse

from csv_import import parse_csv
from db import DEMO_DATABASE, ROOT, init_db, insert_missing

DEMO_CSV = ROOT / 'examples' / 'demo_2025.csv'


def seed_demo(database=DEMO_DATABASE):
    """Validate all samples before writing; never modify existing records."""
    rows, errors = parse_csv(DEMO_CSV.read_bytes())
    if errors:
        raise ValueError('Некорректный демонстрационный набор: ' + '; '.join(errors))
    init_db(database)
    inserted = insert_missing(database, rows)
    return inserted, len(rows) - inserted


def main(argv=None, database=DEMO_DATABASE):
    parser = argparse.ArgumentParser(description='Вымышленные учебные данные за 2025 год; отдельная демонстрационная БД.')
    parser.add_argument('--serve', action='store_true', help='После загрузки открыть локальное Flask-приложение с демонстрационной БД.')
    args = parser.parse_args(argv)
    inserted, skipped = seed_demo(database)
    print(f'Демонстрационные данные (вымышленные, 2025 год).')
    print(f'Добавлено месяцев: {inserted}. Уже существует, сохранено без изменений: {skipped}.')
    print(f'Демонстрационная БД: {database}')
    if args.serve:
        from app import create_app
        create_app(database, demo_mode=True).run(host='127.0.0.1', port=5000, debug=False)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
