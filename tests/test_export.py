import csv
import io
from csv_export import raw_report, analytics_report, detail_report
from csv_import import parse_csv
from pathlib import Path
import pytest


def rows():
    data,errors=parse_csv((Path(__file__).resolve().parents[1]/'examples/demo_2025.csv').read_bytes())
    assert not errors
    return data


def read(content, delimiter=';'):
    assert content.startswith(b'\xef\xbb\xbf')
    return list(csv.DictReader(io.StringIO(content.decode('utf-8-sig')),delimiter=delimiter))


def test_raw_roundtrip():
    source=rows(); actual,errors=parse_csv(raw_report(source[::-1]))
    assert not errors and actual==source


def test_raw_empty():
    assert read(raw_report([]),',')==[]


def test_analytics_values():
    start,end,content=analytics_report(rows(),'2025-01','2025-01')
    r=read(content)
    assert (start,end)==('2025-01','2025-01')
    assert [x['Текущее значение'] for x in r]==['100000.00','30000.00','30.00','5000.00']
    assert r[0]['План, руб.']=='95000.00' and r[0]['Изменение, %']==''


def test_comparison():
    r=read(analytics_report(rows(),'2025-02','2025-02')[2])
    assert r[0]['Изменение, %']=='20.00' and r[2]['Изменение, %']==''


def test_missing_and_zero():
    r=read(detail_report(rows(),'2025-06','2025-06')[2])[0]
    assert r['Выручка, руб.']=='0.00' and r['ROS, %']=='' and r['Заказы']=='0'
    assert r['Прибыль: выполнение, %']=='' and r['Прибыль, руб.']=='-35000.00'
    r=read(detail_report(rows(),'2025-12','2026-01')[2])[1]
    assert r['Статус']=='Нет данных' and r['Выручка, руб.']=='' and r['Заказы']==''


def test_incomplete_analytics():
    r=read(analytics_report(rows(),'2025-12','2026-01')[2])
    assert all(x['Текущее значение']=='' and x['План, руб.']=='' and x['Изменение, %']=='' for x in r)


@pytest.mark.parametrize('report',[analytics_report,detail_report])
def test_invalid_period(report):
    with pytest.raises(ValueError): report(rows(),'2025-01','2026-01')
