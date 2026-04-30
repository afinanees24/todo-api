from flask import Flask, request, jsonify
import sqlite3
import os
import json

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False
DB = 'tasks.db'

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute('''CREATE TABLE IF NOT EXISTS tasks (
        number INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT NOT NULL,
        finished INTEGER DEFAULT 0
    )''')
    conn.commit()
    conn.close()

def row_to_dict(row):
    return {'number': row[0], 'task': row[1], 'finished': bool(row[2])}

def pretty(data, status=200):
    return app.response_class(
        json.dumps(data, indent=2),
        status=status,
        mimetype='application/json'
    )

@app.route('/')
def home():
    return pretty({'message': 'Task List API', 'how_to_use': 'Visit /tasks to see all tasks'})

@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = sqlite3.connect(DB)
    rows = conn.execute('SELECT * FROM tasks').fetchall()
    conn.close()
    return pretty([row_to_dict(r) for r in rows])

@app.route('/tasks', methods=['POST'])
def create_task():
    task_text = request.json.get('task')
    if not task_text:
        return pretty({'error': 'task required'}, 400)
    conn = sqlite3.connect(DB)
    cur = conn.execute('INSERT INTO tasks (task) VALUES (?)', (task_text,))
    conn.commit()
    new_number = cur.lastrowid
    conn.close()
    return pretty({'number': new_number, 'task': task_text, 'finished': False}, 201)

@app.route('/tasks/<int:number>', methods=['PUT'])
def update_task(number):
    data = request.json
    conn = sqlite3.connect(DB)
    row = conn.execute('SELECT * FROM tasks WHERE number = ?', (number,)).fetchone()
    if not row:
        conn.close()
        return pretty({'error': 'not found'}, 404)
    task_text = data.get('task', row[1])
    finished = int(data.get('finished', row[2]))
    conn.execute('UPDATE tasks SET task = ?, finished = ? WHERE number = ?', (task_text, finished, number))
    conn.commit()
    conn.close()
    return pretty({'number': number, 'task': task_text, 'finished': bool(finished)})

@app.route('/tasks/<int:number>', methods=['DELETE'])
def delete_task(number):
    conn = sqlite3.connect(DB)
    cur = conn.execute('DELETE FROM tasks WHERE number = ?', (number,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return pretty({'error': 'not found'}, 404)
    return '', 204

init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
