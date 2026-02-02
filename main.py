from flask import Flask, render_template, request, jsonify, send_from_directory, Response
import sqlite3
from datetime import datetime
import os
import csv
import io

app = Flask(__name__)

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

@app.route('/')
def index():
    return render_template('public.html')

@app.route('/submit', methods=['POST'])
def submit():
    data = request.json
    level = data.get('level')
    
    valid_levels = ['Muito Satisfeito', 'Satisfeito', 'Indiferente', 'Insatisfeito']
    if level not in valid_levels:
        return jsonify({'status': 'error', 'message': 'Invalid level'}), 400
        
    now = datetime.now()
    date_str = now.strftime('%Y-%m-%d')
    time_str = now.strftime('%H:%M:%S')
    day_str = now.strftime('%A')
    
    # Portuguese translation for day of week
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
def admin():
    conn = get_db_connection()
    
    # Summary stats
    rows = conn.execute('SELECT satisfaction_level, COUNT(*) as count FROM responses GROUP BY satisfaction_level').fetchall()
    stats = {row['satisfaction_level']: row['count'] for row in rows}
    
    total = sum(stats.values())
    
    # All records for history
    history = conn.execute('SELECT * FROM responses ORDER BY date DESC, time DESC LIMIT 100').fetchall()
    
    conn.close()
    return render_template('admin.html', stats=stats, total=total, history=history)

@app.route('/export/<format>')
def export(format):
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM responses ORDER BY date DESC, time DESC').fetchall()
    conn.close()
    
    if format == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Nível', 'Data', 'Hora', 'Dia da Semana'])
        for row in rows:
            writer.writerow([row['id'], row['satisfaction_level'], row['date'], row['time'], row['day_of_week']])
        
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-disposition": "attachment; filename=satisfacao.csv"}
        )
    
    elif format == 'txt':
        output = io.StringIO()
        for row in rows:
            output.write(f"ID: {row['id']} | Nível: {row['satisfaction_level']} | Data: {row['date']} | Hora: {row['time']} | Dia: {row['day_of_week']}\n")
            
        return Response(
            output.getvalue(),
            mimetype="text/plain",
            headers={"Content-disposition": "attachment; filename=satisfacao.txt"}
        )
    
    return Response("Invalid format", status=400)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
