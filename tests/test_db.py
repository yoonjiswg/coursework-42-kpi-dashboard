import sqlite3
import pytest
from db import init_db, connect, count_records

def test_persistence(tmp_path):
    path = tmp_path / 'instance' / 'test.sqlite3'
    init_db(path)
    conn = connect(path)
    with conn:
        conn.execute('INSERT INTO monthly_metrics VALUES (?,?,?,?,?,?,?,?)', (1,'2025-01-01',10000,7000,20,10,10000,3000))
    conn.close()
    init_db(path)
    assert count_records(path) == 1

@pytest.mark.parametrize('month,revenue,orders', [('2025-02-02',100,1),('2025-13-01',100,1),('2025-02-01',-1,1),('2025-02-01',100,1.5)])
def test_constraints(tmp_path, month, revenue, orders):
    path = tmp_path / 'test.sqlite3'
    init_db(path)
    conn = connect(path)
    with pytest.raises(sqlite3.IntegrityError), conn:
        conn.execute('INSERT INTO monthly_metrics VALUES (?,?,?,?,?,?,?,?)',(1,month,revenue,0,orders,0,0,0))
    conn.close()
    assert count_records(path) == 0

def test_unique_month(tmp_path):
    path = tmp_path / 'test.sqlite3'
    init_db(path)
    conn = connect(path)
    with conn:
        conn.execute('INSERT INTO monthly_metrics VALUES (?,?,?,?,?,?,?,?)',(1,'2025-01-01',0,0,0,0,0,0))
    with pytest.raises(sqlite3.IntegrityError), conn:
        conn.execute('INSERT INTO monthly_metrics VALUES (?,?,?,?,?,?,?,?)',(2,'2025-01-01',0,0,0,0,0,0))
    conn.close()
    assert count_records(path) == 1
