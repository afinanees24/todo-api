from flask import Flask, request, jsonify, render_template_string
import sqlite3
import os

app = Flask(__name__)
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

@app.route('/')
def home():
    return jsonify({'message': 'Task List API', 'how_to_use': 'Visit /tasks/view to see all tasks'})

@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = sqlite3.connect(DB)
    rows = conn.execute('SELECT * FROM tasks').fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])

@app.route('/tasks', methods=['POST'])
def create_task():
    task_text = request.json.get('task')
    if not task_text:
        return jsonify({'error': 'task required'}), 400
    conn = sqlite3.connect(DB)
    cur = conn.execute('INSERT INTO tasks (task) VALUES (?)', (task_text,))
    conn.commit()
    new_number = cur.lastrowid
    conn.close()
    return jsonify({'number': new_number, 'task': task_text, 'finished': False}), 201

@app.route('/tasks/<int:number>', methods=['PUT'])
def update_task(number):
    data = request.json
    conn = sqlite3.connect(DB)
    row = conn.execute('SELECT * FROM tasks WHERE number = ?', (number,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'not found'}), 404
    task_text = data.get('task', row[1])
    finished = int(data.get('finished', row[2]))
    conn.execute('UPDATE tasks SET task = ?, finished = ? WHERE number = ?', (task_text, finished, number))
    conn.commit()
    conn.close()
    return jsonify({'number': number, 'task': task_text, 'finished': bool(finished)})

@app.route('/tasks/<int:number>', methods=['DELETE'])
def delete_task(number):
    conn = sqlite3.connect(DB)
    cur = conn.execute('DELETE FROM tasks WHERE number = ?', (number,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()
    if deleted == 0:
        return jsonify({'error': 'not found'}), 404
    return '', 204

PAGE_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>My Task List</title>
    <style>
        body { font-family: -apple-system, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; background: #f5f5f5; }
        h1 { color: #333; }
        .task { background: white; padding: 15px; margin: 10px 0; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        .task.done { opacity: 0.5; text-decoration: line-through; }
        .empty { text-align: center; color: #888; padding: 40px; }
        form { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }
        input[type=text] { width: 70%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; font-size: 16px; }
        button { padding: 10px 20px; background: #007aff; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
        button:hover { background: #005bb5; }
        .delete-btn { background: #ff3b30; padding: 6px 12px; font-size: 14px; }
        .delete-btn:hover { background: #c82828; }
        .toggle-btn { background: #34c759; padding: 6px 12px; font-size: 14px; margin-right: 8px; }
        .toggle-btn:hover { background: #248a3d; }
        .number { color: #888; font-size: 14px; margin-right: 10px; }
    </style>
</head>
<body>
    <h1>📝 My Task List</h1>
    <form onsubmit="addTask(event)">
        <input type="text" id="newTask" placeholder="What do you need to do?" required>
        <button type="submit">Add Task</button>
    </form>
    <div id="taskList"></div>

    <script>
        async function loadTasks() {
            const res = await fetch('/tasks');
            const tasks = await res.json();
            const list = document.getElementById('taskList');
            if (tasks.length === 0) {
                list.innerHTML = '<div class="empty">No tasks yet. Add one above!</div>';
                return;
            }
            list.innerHTML = tasks.map(t => `
                <div class="task ${t.finished ? 'done' : ''}">
                    <span><span class="number">#${t.number}</span> ${t.task}</span>
                    <span>
                        <button class="toggle-btn" onclick="toggleTask(${t.number}, ${!t.finished})">
                            ${t.finished ? 'Undo' : 'Done'}
                        </button>
                        <button class="delete-btn" onclick="deleteTask(${t.number})">Delete</button>
                    </span>
                </div>
            `).join('');
        }

        async function addTask(e) {
            e.preventDefault();
            const input = document.getElementById('newTask');
            await fetch('/tasks', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({task: input.value})
            });
            input.value = '';
            loadTasks();
        }

        async function toggleTask(number, finished) {
            await fetch('/tasks/' + number, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({finished: finished})
            });
            loadTasks();
        }

        async function deleteTask(number) {
            await fetch('/tasks/' + number, {method: 'DELETE'});
            loadTasks();
        }

        loadTasks();
    </script>
</body>
</html>
'''

@app.route('/tasks/view')
def view_tasks():
    return render_template_string(PAGE_HTML)

init_db()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
