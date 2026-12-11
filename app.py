
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("tasks.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            deadline TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()

    total = len(tasks)
    pending = sum(t["status"] == "Pending" for t in tasks)
    progress = sum(t["status"] == "In Progress" for t in tasks)
    completed = sum(t["status"] == "Completed" for t in tasks)

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        total=total,
        pending=pending,
        progress=progress,
        completed=completed
    )

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    deadline = request.form.get("deadline", "")

    if not title:
        return redirect(url_for("index"))

    conn = get_db()
    conn.execute(
        "INSERT INTO tasks (title, description, deadline) VALUES (?, ?, ?)",
        (title, description, deadline)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("index"))

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_task(id):
    conn = get_db()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        deadline = request.form.get("deadline", "")
        status = request.form.get("status", "Pending")

        if not title or status not in ["Pending", "In Progress", "Completed"]:
            conn.close()
            return redirect(url_for("edit_task", id=id))

        conn.execute("""
            UPDATE tasks
            SET title=?, description=?, deadline=?, status=?
            WHERE id=?
        """, (title, description, deadline, status, id))

        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    task = conn.execute(
        "SELECT * FROM tasks WHERE id=?", (id,)
    ).fetchone()

    conn.close()

    if task is None:
        return "Task not found", 404

    return render_template("edit.html", task=task)

@app.route("/delete/<int:id>", methods=["POST"])
def delete_task(id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
