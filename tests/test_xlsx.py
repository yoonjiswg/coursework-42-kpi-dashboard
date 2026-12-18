import io
from datetime import datetime
from pathlib import Path
import pytest
from openpyxl import load_workbook
from csv_import import parse_csv
from xlsx_export import raw_xlsx, analytics_xlsx, detail_xlsx


def rows():
    data, errors = parse_csv((Path(__file__).resolve().parents[1]/'examples/demo_2025.csv').read_bytes())
    assert not errors
    return data


def sheet(content):
    return load_workbook(io.BytesIO(content)).active


def test_raw():
    ws=sheet(raw_xlsx(rows()))
    assert ws.max_row==13 and ws.max_column==7
    assert ws['A2'].value==datetime(2025,1,1) and ws['B2'].value==100000 and ws['D2'].value==20
    assert ws.freeze_panes=='A2' and ws.auto_filter.ref=='A1:G13'
    assert all(c.alignment.horizontal=='left' for row in ws for c in row)


def test_empty():
    assert sheet(raw_xlsx([])).max_row==1


def test_analytics():
    ws=sheet(analytics_xlsx(rows(),'2025-01','2025-01')[2])
    assert [ws.cell(i,10).value for i in range(2,6)]==[100000,30000,.3,5000]
    assert ws['J4'].number_format=='0.00%' and ws['N2'].value==95000


def test_detail():
    ws=sheet(detail_xlsx(rows(),'2025-06','2025-06')[2])
    assert ws['C2'].value==0 and ws['E2'].value==-35000 and ws['F2'].value is None and ws['H2'].value==0 and ws['Q2'].value is None
    ws=sheet(detail_xlsx(rows(),'2025-12','2026-01')[2])
    assert ws['B3'].value=='Нет данных' and ws['C3'].value is None


@pytest.mark.parametrize('report',[analytics_xlsx,detail_xlsx])
def test_invalid(report):
    with pytest.raises(ValueError): report(rows(),'2025-01','2026-01')


def test_ui_styles():
    root=Path(__file__).resolve().parents[1]
    css=(root/'static/css/style.css').read_text()
    assert 'text-align:right' not in css and 'min-width:1050px' in css and '.month-axis-label{font-size:8px}' in css
    for name in ('data','dashboard','detail'):
        assert '_xlsx' in (root/f'templates/{name}.html').read_text()
