import pytest
from validation import validate, money, FIELDS
from csv_import import parse_csv
from db import init_db, insert_many, records, update_record, delete_record, Conflict
BASE=dict(zip(FIELDS,['2026-01','100000.01','70000','20','18','110000','-35000']))
HEADER=','.join(FIELDS)+'\n'
LINE='2026-01-01,100000,70000,20,18,110000,35000\n'
@pytest.mark.parametrize('field,value',[('month','2026-13'),('month','2026-01-02'),('revenue','-1'),('expenses','1.001'),('orders','1.5'),('clients','-1'),('revenue','NaN'),('revenue','1e3'),('profit_plan','9999999999999999999'),('orders','9223372036854775808'),('clients','')])
def test_invalid(field,value):
    assert field in validate(dict(BASE,**{field:value}))[1]
def test_money():
    row,errors=validate(BASE); assert not errors
    assert row['revenue_kopecks']==10000001 and row['profit_plan_kopecks']==-3500000
    assert money(row['revenue_kopecks'])=='100000.01'
@pytest.mark.parametrize('text',[HEADER, 'wrong\n',HEADER+LINE+LINE,HEADER+LINE+'bad\n',HEADER+LINE.replace('70000','-1')])
def test_csv_invalid(text):
    rows,errors=parse_csv(text.encode()); assert not rows and errors
def test_csv_valid():
    rows,errors=parse_csv((HEADER+LINE).encode()); assert len(rows)==1 and not errors
    assert parse_csv((HEADER+LINE).encode(),['2026-01-01'])[1]
def test_crud_atomic(tmp_path):
    path=tmp_path/'db'; init_db(path); row=validate(BASE)[0]; insert_many(path,[row]); rid=records(path)[0]['id']
    with pytest.raises(Conflict): insert_many(path,[dict(row,month='2026-02-01'),row])
    assert len(records(path))==1
    assert update_record(path,rid,dict(row,orders=0))==1
    init_db(path); assert records(path)[0]['orders']==0
    assert delete_record(path,rid)==1 and not records(path)
