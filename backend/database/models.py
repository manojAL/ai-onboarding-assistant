"""
Functions for reading/writing sessions, messages, and tasks.
Every function here returns plain dicts shaped exactly like the frontend's
TypeScript types (Session, Message, Task) so app.py can return them directly
as JSON with no extra transformation.
"""

import json
import uuid
from database.db import get_connection


# ---------- SESSIONS ----------

def create_session(title="New chat"):
    session_id = str(uuid.uuid4())
    conn = get_connection()
    conn.execute("INSERT INTO sessions (id, title) VALUES (?, ?)", (session_id, title))
    conn.commit()
    conn.close()
    return {"id": session_id, "title": title, "messages": []}


def get_all_sessions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM sessions ORDER BY created_at DESC").fetchall()
    sessions = []
    for row in rows:
        sessions.append({
            "id": row["id"],
            "title": row["title"],
            "messages": get_messages_for_session(row["id"]),
        })
    conn.close()
    return sessions


# ---------- MESSAGES ----------

def save_message(session_id, role, text=None, task=None):
    """
    task, if provided, is a dict: {type, title, status, readOnly, fields}
    Saves the task row first (if present), then the message row linking to it.
    Returns the full message dict, matching the frontend Message type.
    """
    message_id = str(uuid.uuid4())
    task_id = None

    conn = get_connection()

    if task:
        task_id = str(uuid.uuid4())
        conn.execute(
            """INSERT INTO tasks (id, type, title, status, read_only, fields_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                task_id,
                task["type"],
                task["title"],
                task.get("status", "pending"),
                1 if task.get("readOnly") else 0,
                json.dumps(task["fields"]),
            ),
        )

    conn.execute(
        "INSERT INTO messages (id, session_id, role, text, task_id) VALUES (?, ?, ?, ?, ?)",
        (message_id, session_id, role, text, task_id),
    )
    conn.commit()
    conn.close()

    message = {"id": message_id, "role": role}
    if text:
        message["text"] = text
    if task:
        message["task"] = {**task, "id": task_id}
    return message


def get_messages_for_session(session_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at ASC", (session_id,)
    ).fetchall()

    messages = []
    for row in rows:
        message = {"id": row["id"], "role": row["role"]}
        if row["text"]:
            message["text"] = row["text"]
        if row["task_id"]:
            message["task"] = get_task(row["task_id"])
        messages.append(message)

    conn.close()
    return messages


# ---------- TASKS ----------

def get_task(task_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()
    if not row:
        return None
    task = {
        "type": row["type"],
        "title": row["title"],
        "status": row["status"],
        "fields": json.loads(row["fields_json"]),
    }
    if row["read_only"]:
        task["readOnly"] = True
    return task


def update_task_status(task_id, status):
    """status: 'confirmed' or 'cancelled'"""
    conn = get_connection()
    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()


def get_task_by_message_id(message_id):
    """The frontend tracks tasks by their parent message's id, not the task's
    own id — this looks up the task row via that message."""
    conn = get_connection()
    row = conn.execute("SELECT task_id FROM messages WHERE id = ?", (message_id,)).fetchone()
    conn.close()
    if not row or not row["task_id"]:
        return None
    task = get_task(row["task_id"])
    task["id"] = row["task_id"]
    return task


def get_session_id_for_message(message_id):
    conn = get_connection()
    row = conn.execute("SELECT session_id FROM messages WHERE id = ?", (message_id,)).fetchone()
    conn.close()
    return row["session_id"] if row else None