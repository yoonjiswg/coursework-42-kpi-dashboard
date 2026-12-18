from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / 'instance' / 'dashboard.sqlite3'
DEMO_DATABASE = ROOT / 'instance' / 'demo.sqlite3'

def connect(path=DATABASE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(path=DATABASE):
    conn = connect(path)
    try:
        with conn:
            conn.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))
    finally:
        conn.close()

def count_records(path=DATABASE):
    conn = connect(path)
    try:
        return conn.execute('SELECT COUNT(*) FROM monthly_metrics').fetchone()[0]
    finally:
        conn.close()

from validation import COLUMNS
from contextlib import closing

class Conflict(ValueError):
    pass

def records(path):
    with closing(connect(path)) as conn:
        return conn.execute('SELECT * FROM monthly_metrics ORDER BY month DESC').fetchall()

def get_record(path, record_id):
    with closing(connect(path)) as conn:
        return conn.execute('SELECT * FROM monthly_metrics WHERE id=?',(record_id,)).fetchone()

def insert_many(path, rows):
    with closing(connect(path)) as conn, conn:
        conn.execute('BEGIN IMMEDIATE')
        for row in rows:
            if conn.execute('SELECT 1 FROM monthly_metrics WHERE month=?',(row['month'],)).fetchone():
                raise Conflict('Месяц '+row['month'][:7]+' уже существует.')
            conn.execute('INSERT INTO monthly_metrics ('+','.join(COLUMNS)+') VALUES (?,?,?,?,?,?,?)',tuple(row[c] for c in COLUMNS))

def update_record(path, record_id, row):
    with closing(connect(path)) as conn, conn:
        conn.execute('BEGIN IMMEDIATE')
        if conn.execute('SELECT 1 FROM monthly_metrics WHERE month=? AND id<>?',(row['month'],record_id)).fetchone():
            raise Conflict('Этот месяц уже существует.')
        return conn.execute('UPDATE monthly_metrics SET '+','.join(c+'=?' for c in COLUMNS)+' WHERE id=?',tuple(row[c] for c in COLUMNS)+(record_id,)).rowcount

def delete_record(path, record_id):
    with closing(connect(path)) as conn, conn:
        return conn.execute('DELETE FROM monthly_metrics WHERE id=?',(record_id,)).rowcount


def insert_missing(path, rows):
    """Insert only absent months in one transaction, without overwriting records."""
    inserted = 0
    with closing(connect(path)) as conn, conn:
        conn.execute('BEGIN IMMEDIATE')
        for row in rows:
            cursor = conn.execute(
                'INSERT INTO monthly_metrics (' + ','.join(COLUMNS) + ') '
                'VALUES (?,?,?,?,?,?,?) ON CONFLICT(month) DO NOTHING',
                tuple(row[c] for c in COLUMNS),
            )
            inserted += cursor.rowcount
    return inserted
