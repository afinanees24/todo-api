# todo-api

A small to-do list API in Flask with a SQLite file behind it. I built it to get comfortable with REST routes, JSON responses and status codes before using them in bigger projects.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

It starts on http://127.0.0.1:5000 and creates `tasks.db` next to the script the first time it runs.

## Endpoints

| Method | Path              | What it does                          |
|--------|-------------------|---------------------------------------|
| GET    | `/`               | Hello message                          |
| GET    | `/tasks`          | List every task                        |
| POST   | `/tasks`          | Add a task (`{"task": "buy milk"}`)    |
| PUT    | `/tasks/<number>` | Update text and/or `finished`          |
| DELETE | `/tasks/<number>` | Delete a task                          |

## Examples

```bash
# add one
curl -X POST http://127.0.0.1:5000/tasks -H "Content-Type: application/json" -d '{"task": "buy milk"}'

# mark it done
curl -X PUT http://127.0.0.1:5000/tasks/1 -H "Content-Type: application/json" -d '{"finished": true}'

# list
curl http://127.0.0.1:5000/tasks
```

Responses are pretty-printed JSON so they're easy to read in the terminal.

## Things I'd add next

- Filter `/tasks?finished=true`
- Due dates
- Proper tests
