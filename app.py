import os
import io
from flask import Flask, render_template, request, redirect, url_for, flash, abort, send_from_directory, send_file
from flask_wtf.csrf import CSRFProtect, CSRFError
from dotenv import load_dotenv
from db import ROOT, DATABASE, init_db, records, get_record, insert_many, update_record, delete_record, Conflict
from validation import validate, money, FIELDS, COLUMNS
from csv_import import parse_csv
from dashboard import build_dashboard, display
from detail import build_detail
from presentation import month_label, month_list
from csv_export import raw_report, analytics_report, detail_report
from xlsx_export import raw_xlsx, analytics_xlsx, detail_xlsx

LABELS = dict(zip(FIELDS, ('Месяц','Выручка, ₽','Операционные расходы, ₽','Количество заказов','Число клиентов','План выручки, ₽','План прибыли, ₽')))

def create_app(database=DATABASE, *, demo_mode=False):
    load_dotenv(ROOT / '.env')
    secret = os.environ.get('SECRET_KEY', '')
    if len(secret) < 32:
        raise RuntimeError('Задайте SECRET_KEY длиной не менее 32 символов в .env. См. README.md.')
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secret, DEBUG=False, MAX_CONTENT_LENGTH=2*1024*1024, DEMO_MODE=demo_mode)
    CSRFProtect(app)
    init_db(database)
    app.jinja_env.filters['money'] = money
    app.jinja_env.filters['month_label'] = month_label
    app.jinja_env.filters['month_list'] = month_list
    app.jinja_env.globals['display'] = display
    def data_page(values=None, errors=None, import_errors=None, status=200):
        return render_template('data.html', page='data', heading='Управление данными', rows=records(database), values=values or {}, errors=errors or {}, import_errors=import_errors or [], labels=LABELS), status
    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return 'Запрос отклонён: обновите страницу и повторите действие.', 400
    @app.errorhandler(413)
    def too_large(error):
        return 'Файл слишком большой. Максимальный размер запроса — 2 МБ.', 413
    @app.get('/')
    def dashboard():
        rows = records(database)
        try:
            context = build_dashboard(rows, request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return render_template('dashboard.html', page='dashboard', heading='Финансовые показатели', error=str(exc), start=request.args.get('start',''), end=request.args.get('end','')), 400
        return render_template('dashboard.html', page='dashboard', heading='Финансовые показатели', **context)
    @app.route('/data', methods=['GET','POST'])
    def data():
        if request.method == 'GET': return data_page()
        row, errors = validate(request.form)
        if not errors:
            try: insert_many(database,[row])
            except Conflict as exc: errors['month'] = str(exc)
        if errors: return data_page(request.form,errors,status=400)
        flash('Запись сохранена.'); return redirect(url_for('data'))
    @app.route('/data/<int:record_id>/edit', methods=['GET','POST'])
    def edit(record_id):
        record = get_record(database,record_id)
        if record is None: abort(404)
        errors = {}
        values = {f: (money(record[c]) if c.endswith('_kopecks') else str(record[c])) for f,c in zip(FIELDS,COLUMNS)}
        values['month'] = values['month'][:7]
        if request.method == 'POST':
            values = request.form
            row, errors = validate(values)
            if not errors:
                try:
                    if not update_record(database,record_id,row): abort(404)
                except Conflict as exc: errors['month'] = str(exc)
            if not errors:
                flash('Запись обновлена.'); return redirect(url_for('data'))
        return render_template('edit.html',page='data',heading='Редактирование записи',values=values,errors=errors,labels=LABELS), 400 if errors else 200
    @app.route('/data/<int:record_id>/delete', methods=['GET','POST'])
    def delete(record_id):
        record = get_record(database,record_id)
        if record is None: abort(404)
        if request.method == 'POST':
            if request.form.get('confirm') != 'yes': abort(400)
            if not delete_record(database,record_id): abort(404)
            flash('Запись удалена.'); return redirect(url_for('data'))
        return render_template('delete.html',page='data',heading='Подтверждение удаления',record=record)
    @app.post('/data/import')
    def import_data():
        file = request.files.get('file')
        if not file or not file.filename.lower().endswith('.csv'): return data_page(import_errors=['Выберите CSV-файл.'],status=400)
        rows, errors = parse_csv(file.read(), (r['month'] for r in records(database)))
        if not errors:
            try: insert_many(database,rows)
            except Conflict as exc: errors.append(str(exc))
        if errors: return data_page(import_errors=errors,status=400)
        flash(f'Импортировано записей: {len(rows)}.'); return redirect(url_for('data'))
    @app.get('/data/template')
    def template():
        return send_from_directory(ROOT/'examples','template.csv',as_attachment=True)
    @app.get('/detail')
    def detail():
        try:
            context = build_detail(records(database), request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return render_template('detail.html', page='detail', heading='Месячная детализация',
                                   error=str(exc), start=request.args.get('start', ''),
                                   end=request.args.get('end', '')), 400
        return render_template('detail.html', page='detail', heading='Месячная детализация', **context)
    def download_csv(content, filename):
        response = send_file(io.BytesIO(content), mimetype='text/csv; charset=utf-8', as_attachment=True, download_name=filename, max_age=0)
        response.headers['Cache-Control'] = 'no-store'
        return response
    @app.get('/data/export')
    def export_data():
        return download_csv(raw_report(records(database)), 'data_all.csv')
    @app.get('/dashboard/export')
    def export_dashboard():
        try:
            start,end,content = analytics_report(records(database), request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return str(exc), 400
        return download_csv(content, f'analytics_{start}_{end}.csv')
    @app.get('/detail/export')
    def export_detail():
        try:
            start,end,content = detail_report(records(database), request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return str(exc), 400
        return download_csv(content, f'detail_{start}_{end}.csv')
    def download_xlsx(content, filename):
        response = send_file(io.BytesIO(content), mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', as_attachment=True, download_name=filename, max_age=0)
        response.headers['Cache-Control'] = 'no-store'
        return response
    @app.get('/data/export.xlsx')
    def export_data_xlsx():
        return download_xlsx(raw_xlsx(records(database)), 'data_all.xlsx')
    @app.get('/dashboard/export.xlsx')
    def export_dashboard_xlsx():
        try:
            start,end,content = analytics_xlsx(records(database), request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return str(exc), 400
        return download_xlsx(content, f'analytics_{start}_{end}.xlsx')
    @app.get('/detail/export.xlsx')
    def export_detail_xlsx():
        try:
            start,end,content = detail_xlsx(records(database), request.args.get('start'), request.args.get('end'))
        except ValueError as exc:
            return str(exc), 400
        return download_xlsx(content, f'detail_{start}_{end}.xlsx')
    return app

if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=5000, debug=False)
