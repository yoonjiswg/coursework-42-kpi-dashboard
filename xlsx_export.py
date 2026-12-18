"""Excel reports reuse the validated CSV report data and its rounding rules."""
import csv
import io
from datetime import date
from decimal import Decimal
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from csv_export import raw_report, analytics_report, detail_report

RAW_HEADERS = ['Месяц','Выручка, руб.','Операционные расходы, руб.','Количество заказов','Число клиентов','План выручки, руб.','План прибыли, руб.']


def workbook(content, kind):
    rows = list(csv.reader(io.StringIO(content.decode('utf-8-sig')), delimiter=',' if kind=='raw' else ';'))
    wb = Workbook(); ws = wb.active
    ws.title = {'raw':'Данные','analytics':'Аналитика','detail':'Детализация'}[kind]
    ws.append(RAW_HEADERS if kind=='raw' else rows[0])
    for row in rows[1:]:
        values=[]; formats=[]
        for i, value in enumerate(row):
            fmt='General'
            if not value:
                value=None
            elif (kind in ('raw','detail') and i==0) or (kind=='analytics' and 1<=i<=4):
                value=date.fromisoformat(value if len(value)==10 else value+'-01'); fmt='mm.yyyy'
            elif (kind=='raw' and i>=1) or (kind=='detail' and i>=2) or (kind=='analytics' and i>=9):
                percent=(kind=='detail' and i in (5,12,16)) or (kind=='analytics' and (i in (12,16) or (row[0]=='ROS, %' and i in (9,10))))
                integer=(kind=='raw' and i in (3,4)) or (kind=='detail' and i in (7,8))
                value=Decimal(value)
                if percent: value/=100; fmt='0.00%'
                elif integer: value=int(value); fmt='0'
                else: fmt='#,##0.00'
            values.append(value); formats.append(fmt)
        ws.append(values)
        for cell,fmt in zip(ws[ws.max_row],formats): cell.number_format=fmt
    for cell in ws[1]:
        cell.fill=PatternFill('solid',fgColor='493344'); cell.font=Font(color='FFFFFF',bold=True)
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment=Alignment(horizontal='left',vertical='center',wrap_text=True)
            if cell.row>1 and cell.row%2==0: cell.fill=PatternFill('solid',fgColor='F6F3EE')
            if isinstance(cell.value,str): cell.data_type='s'
    for col in ws.columns:
        ws.column_dimensions[get_column_letter(col[0].column)].width=min(45,max(15,max(len(str(c.value or '')) for c in col)+3))
    ws.row_dimensions[1].height=32
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    stream=io.BytesIO(); wb.save(stream); return stream.getvalue()


def raw_xlsx(rows): return workbook(raw_report(rows),'raw')


def analytics_xlsx(rows,start=None,end=None):
    start,end,content=analytics_report(rows,start,end)
    return start,end,workbook(content,'analytics')


def detail_xlsx(rows,start=None,end=None):
    start,end,content=detail_report(rows,start,end)
    return start,end,workbook(content,'detail')
