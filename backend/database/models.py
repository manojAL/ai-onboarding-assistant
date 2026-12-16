"""
Functions for reading/writing sessions, messages, and tasks.
Every function here returns plain dicts shaped exactly like the frontend's
TypeScript types (Session, Message, Task) so app.py can return them directly
as JSON with no extra transformation.
"""

import json
import uuid
import config
from database.db import get_connection


# ---------- SESSIONS ----------

def create_session(title="New chat"):
    session_id = str(uuid.uuid4())
    conn = get_connection()
    conn.execute("INSERT INTO sessions (id, title) VALUES (?, ?)", (session_id, title))
    conn.commit()
    conn.close()
    return {"id": session_id, "title": title, "messages": []}


def session_exists(session_id):
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM sessions WHERE id = ?", (session_id,)).fetchone()
    conn.close()
    return row is not None


def update_session_title_if_default(session_id, first_user_text):
    """Set a concise session title from the first message if still 'New chat'."""
    conn = get_connection()
    row = conn.execute("SELECT title FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not row or row["title"] != "New chat":
        conn.close()
        return row["title"] if row else None

    cleaned = " ".join(first_user_text.strip().split())
    new_title = cleaned[:44].rstrip() + ("…" if len(cleaned) > 44 else "")
    if not new_title:
        new_title = "New chat"

    conn.execute("UPDATE sessions SET title = ? WHERE id = ?", (new_title, session_id))
    conn.commit()
    conn.close()
    return new_title


def delete_session(session_id):
    """Delete a session, its messages, and any linked tasks."""
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM sessions WHERE id = ?", (session_id,)).fetchone()
    if not row:
        conn.close()
        return False

    task_rows = conn.execute(
        "SELECT task_id FROM messages WHERE session_id = ? AND task_id IS NOT NULL",
        (session_id,),
    ).fetchall()
    task_ids = [r["task_id"] for r in task_rows]

    conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    for task_id in task_ids:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()
    return True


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

def save_message(session_id, role, text=None, task=None, sources=None):
    """
    task, if provided, is a dict: {type, title, status, readOnly, fields}
    Saves the task row first (if present), then the message row linking to it.
    Returns the full message dict, matching the frontend Message type.
    """
    message_id = str(uuid.uuid4())
    task_id = None
    sources_json = json.dumps(sources) if sources else None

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
        """INSERT INTO messages (id, session_id, role, text, task_id, sources_json)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (message_id, session_id, role, text, task_id, sources_json),
    )
    conn.commit()
    conn.close()

    message = {"id": message_id, "role": role}
    if text:
        message["text"] = text
    if task:
        message["task"] = {**task, "id": task_id}
    if sources:
        message["sources"] = sources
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
        if row["sources_json"]:
            try:
                parsed_sources = json.loads(row["sources_json"])
                if parsed_sources:
                    message["sources"] = parsed_sources
            except json.JSONDecodeError:
                pass
        messages.append(message)

    conn.close()
    return messages


def get_recent_chat_history(session_id, limit=config.MAX_HISTORY_MESSAGES):
    """Return recent conversation turns formatted as LLM chat messages."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT role, text FROM messages
           WHERE session_id = ? AND text IS NOT NULL AND TRIM(text) != ''
           ORDER BY created_at DESC LIMIT ?""",
        (session_id, limit),
    ).fetchall()
    conn.close()

    return [
        {"role": row["role"], "content": row["text"]}
        for row in reversed(rows)
    ]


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
    if not task:
        return None
    task["id"] = row["task_id"]
    return task


def get_session_id_for_message(message_id):
    conn = get_connection()
    row = conn.execute("SELECT session_id FROM messages WHERE id = ?", (message_id,)).fetchone()
    conn.close()
    return row["session_id"] if row else None
