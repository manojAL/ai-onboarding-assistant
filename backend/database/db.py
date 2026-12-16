"""SQLite connection + table creation. Run init_db() once on app startup."""

import sqlite3
import config


def get_connection():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,              -- 'user' or 'assistant'
            text TEXT,                        -- nullable: a message can be task-only
            task_id TEXT,                      -- nullable: links to tasks table if present
            sources_json TEXT,                 -- nullable: JSON list of source doc filenames
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
    """)

    # Migrate older databases that predate sources_json
    columns = {
        row["name"]
        for row in cursor.execute("PRAGMA table_info(messages)").fetchall()
    }
    if "sources_json" not in columns:
        cursor.execute("ALTER TABLE messages ADD COLUMN sources_json TEXT")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            type TEXT NOT NULL,               -- e.g. 'schedule_meeting'
            title TEXT NOT NULL,
            status TEXT NOT NULL,              -- 'pending' | 'confirmed' | 'cancelled'
            read_only INTEGER DEFAULT 0,        -- 0 or 1
            fields_json TEXT NOT NULL,           -- JSON string of [{label, value}, ...]
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()