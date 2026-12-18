import sqlite3
import pytest
from db import init_db, connect

BASE = (1, '2025-01-01', 10001, 7002, 20, 10, 12000, 3000)
SQL = 'INSERT INTO monthly_metrics VALUES (?,?,?,?,?,?,?,?)'

@pytest.mark.parametrize('index,value', [(3,-1),(4,-1),(5,-1),(5,1.5),(2,1.25),(3,1.25),(1,None),(2,None),(3,None),(4,None),(5,None),(6,None),(7,None)])
def test_invalid_value(tmp_path,index,value):
    path=tmp_path/'test.sqlite3'
    init_db(path)
    conn=connect(path)
    try:
        with conn:
            conn.execute(SQL, BASE)
        row=list(BASE); row[0]=2; row[1]='2025-02-01'; row[index]=value
        with pytest.raises(sqlite3.IntegrityError), conn:
            conn.execute(SQL,row)
        assert [tuple(r) for r in conn.execute('SELECT * FROM monthly_metrics')] == [BASE]
    finally:
        conn.close()

@pytest.mark.parametrize('row',[BASE,(1,'2025-01-01',0,0,0,0,0,0),(1,'2025-01-01',10001,20002,0,0,0,-10001)])
def test_valid_values(tmp_path,row):
    path=tmp_path/'test.sqlite3'
    init_db(path)
    conn=connect(path)
    with conn:
        conn.execute(SQL,row)
    conn.close()
    init_db(path)
    conn=connect(path)
    try:
        assert tuple(conn.execute('SELECT * FROM monthly_metrics').fetchone()) == row
    finally:
        conn.close()
