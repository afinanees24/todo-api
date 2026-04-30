from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB = 'todos.db'

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute('''CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        done INTEGER DEFAULT 0
    )''')
    conn.commit()
    conn.close()

def row_to_dict(row):
    return {'id': row[0], 'title': row[1], 'done': bool(row[2])}

@app.route('/')
def home():
    return jsonify({'message': 'Todo API'})

@app.route('/todos', methods=['GET'])
def get_todos():
    conn = sqlite3.connect(DB)
    rows = conn.execute('SELECT * FROM todos').fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])

@app.route('/todos', methods=['POST'])
def create_todo():
    title = request.json.get('title')
    if not title:
        return jsonify({'error': 'title required'}), 400
    conn = sqlite3.connect(DB)
    cur = conn.execute('INSERT INTO todos (title) VALUES (?)', (title,))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({'id': new_id, 'title': title, 'done': False}), 201

@app.route('/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.json
    conn = sqlite3.connect(DB)
    row = conn.execute('SELECT * FROM todos WHERE id = ?', (todo_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'not found'}), 404
    title = data.get('title', row[1])
    done = int(data.get('done', row[2]))
    conn.execute('UPDATE todos SET title = ?, done = ? WHERE id = ?', (title, done, todo_id))
    conn.commit()
    conn.close()
    return jsonify({'id': todo_id, 'title': title, 'done': bool(done)})

@app.route('/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    conn = sqlite3.connect(DB)
    cur = conn.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return jsonify({'error': 'not found'}), 404
    return '', 204

init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
