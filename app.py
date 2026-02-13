from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_apscheduler import APScheduler
import os
import json
from datetime import datetime, timedelta
import db_utils

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jobwatchr.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SCHEDULER_API_ENABLED'] = True

db = SQLAlchemy(app)
scheduler = APScheduler()

class MonitorConfig(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    db_type = db.Column(db.String(20), nullable=False)
    db_host = db.Column(db.String(100), nullable=False)
    db_port = db.Column(db.Integer, nullable=False)
    db_user = db.Column(db.String(100), nullable=False)
    db_password = db.Column(db.String(100), nullable=False)
    db_name = db.Column(db.String(100), nullable=False)
    table_name = db.Column(db.String(100), nullable=False)
    id_column = db.Column(db.String(100), nullable=False, default='id')
    status_column = db.Column(db.String(100), nullable=False)
    status_value = db.Column(db.String(100), nullable=False)
    timestamp_column = db.Column(db.String(100), nullable=False)
    threshold_hours = db.Column(db.Integer, nullable=False)
    notification_email = db.Column(db.String(100), nullable=False)
    last_checked = db.Column(db.DateTime)
    last_notified = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

class GlobalSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sendgrid_api_key = db.Column(db.String(200))
    from_email = db.Column(db.String(100))

with app.app_context():
    db.create_all()

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    settings = GlobalSettings.query.first()
    if not settings:
        settings = GlobalSettings()
        db.session.add(settings)
        db.session.commit()
    
    if request.method == 'POST':
        settings.sendgrid_api_key = request.form['sendgrid_api_key']
        settings.from_email = request.form['from_email']
        db.session.commit()
        return redirect(url_for('index'))
    
    return render_template('settings.html', settings=settings)

@app.route('/')
def index():
    configs = MonitorConfig.query.all()
    stats = {
        'total': len(configs),
        'active': len([c for c in configs if c.is_active]),
        'inactive': len([c for c in configs if not c.is_active])
    }
    return render_template('index.html', configs=configs, stats=stats)

@app.route('/add', methods=['GET', 'POST'])
def add_config():
    if request.method == 'POST':
        config = MonitorConfig(
            name=request.form['name'],
            db_type=request.form['db_type'],
            db_host=request.form['db_host'],
            db_port=int(request.form['db_port']),
            db_user=request.form['db_user'],
            db_password=request.form['db_password'],
            db_name=request.form['db_name'],
            table_name=request.form['table_name'],
            id_column=request.form['id_column'],
            status_column=request.form['status_column'],
            status_value=request.form['status_value'],
            timestamp_column=request.form['timestamp_column'],
            threshold_hours=int(request.form['threshold_hours']),
            notification_email=request.form['notification_email']
        )
        db.session.add(config)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_config.html')

@app.route('/toggle/<int:config_id>')
def toggle_monitor(config_id):
    config = MonitorConfig.query.get_or_404(config_id)
    config.is_active = not config.is_active
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:config_id>')
def delete_monitor(config_id):
    config = MonitorConfig.query.get_or_404(config_id)
    db.session.delete(config)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/api/fetch-tables', methods=['POST'])
def api_fetch_tables():
    data = request.json
    try:
        engine = db_utils.get_engine(
            data['db_type'], data['db_host'], data['db_port'],
            data['db_user'], data['db_password'], data['db_name']
        )
        tables = db_utils.get_tables(engine)
        return jsonify({'success': True, 'tables': tables})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/fetch-columns', methods=['POST'])
def api_fetch_columns():
    data = request.json
    try:
        engine = db_utils.get_engine(
            data['db_type'], data['db_host'], data['db_port'],
            data['db_user'], data['db_password'], data['db_name']
        )
        columns = db_utils.get_columns(engine, data['table_name'])
        return jsonify({'success': True, 'columns': columns})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

import monitor_logic

# ... inside the app initialization or after MonitorConfig ...

def scheduled_check():
    with app.app_context():
        configs = MonitorConfig.query.filter_by(is_active=True).all()
        settings = GlobalSettings.query.first()
        for config in configs:
            success, result, notified = monitor_logic.check_monitor(config, settings)
            config.last_checked = datetime.now()
            if notified:
                config.last_notified = datetime.now()
            db.session.commit()

# ... update if __name__ == '__main__': ...
if __name__ == '__main__':
    scheduler.init_app(app)
    scheduler.add_job(id='check_jobs', func=scheduled_check, trigger='interval', minutes=1)
    scheduler.start()
    app.run(debug=True, use_reloader=False) # use_reloader=False to prevent double execution
