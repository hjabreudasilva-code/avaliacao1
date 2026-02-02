from flask import Flask, render_template, request, jsonify, send_from_directory, Response, session, redirect, url_for
import sqlite3
from datetime import datetime, timedelta
import os
import csv
import io
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey' # In a real app, use an environment variable

# Admin Password
ADMIN_PASSWORD = 'admin' # Change this as needed

# Database configuration
DATABASE = 'satisfaction.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        conn = get_db_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                satisfaction_level TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                day_of_week TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

init_db()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('public.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        return render_template('login.html', error='Palavra-passe incorreta')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/submit', methods=['POST'])
def submit():
    data = request.json
    level = data.get('level')
    
    valid_levels = ['Muito Satisfeito', 'Satisfeito', 'Insatisfeito']
    if level not in valid_levels:
        return jsonify({'status': 'error', 'message': 'Invalid level'}), 400
        
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    time_str = now.strftime('%H:%M:%S')
    day_str = now.strftime('%A')
    
    days = {
        'Monday': 'Segunda-feira',
        'Tuesday': 'Terça-feira',
        'Wednesday': 'Quarta-feira',
        'Thursday': 'Quinta-feira',
        'Friday': 'Sexta-feira',
        'Saturday': 'Sábado',
        'Sunday': 'Domingo'
    }
    day_pt = days.get(day_str, day_str)

    conn = get_db_connection()
    conn.execute('INSERT INTO responses (satisfaction_level, date, time, day_of_week) VALUES (?, ?, ?, ?)',
                 (level, date_str, time_str, day_pt))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

@app.route('/admin_2026')
@login_required
def admin():
    filter_date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    compare_date = request.args.get('compare_date')
    
    conn = get_db_connection()
    
    # Current filter stats
    rows = conn.execute('SELECT satisfaction_level, COUNT(*) as count FROM responses WHERE date = ? GROUP BY satisfaction_level', (filter_date,)).fetchall()
    stats = {row['satisfaction_level']: row['count'] for row in rows}
    total = sum(stats.values())
    
    # Comparison stats
    compare_stats = None
    if compare_date:
        c_rows = conn.execute('SELECT satisfaction_level, COUNT(*) as count FROM responses WHERE date = ? GROUP BY satisfaction_level', (compare_date,)).fetchall()
        compare_stats = {row['satisfaction_level']: row['count'] for row in c_rows}
    
    # All time history (limited)
    history = conn.execute('SELECT * FROM responses ORDER BY date DESC, time DESC LIMIT 100').fetchall()
    
    conn.close()
    return render_template('admin.html', stats=stats, total=total, history=history, filter_date=filter_date, compare_date=compare_date, compare_stats=compare_stats)

@app.route('/export/<format>')
@login_required
def export(format):
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM responses ORDER BY date DESC, time DESC').fetchall()
    conn.close()
    
    if format == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Relatorio de Satisfacao - AutoPremium'])
        writer.writerow(['Gerado em:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        writer.writerow(['ID', 'Nivel', 'Data', 'Hora', 'Dia da Semana'])
        for row in rows:
            writer.writerow([row['id'], row['satisfaction_level'], row['date'], row['time'], row['day_of_week']])
        
        return Response(output.getvalue(), mimetype="text/csv", headers={"Content-disposition": "attachment; filename=satisfacao.csv"})
    
    elif format == 'txt':
        output = io.StringIO()
        output.write("RELATÓRIO DE SATISFAÇÃO - AUTOPREMIUM\n")
        output.write(f"Gerado em: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output.write("-" * 40 + "\n\n")
        for row in rows:
            output.write(f"ID: {row['id']} | Nível: {row['satisfaction_level']} | Data: {row['date']} | Hora: {row['time']} | Dia: {row['day_of_week']}\n")
            
        return Response(output.getvalue(), mimetype="text/plain", headers={"Content-disposition": "attachment; filename=satisfacao.txt"})
    
    return Response("Invalid format", status=400)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
