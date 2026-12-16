import os, sqlite3
from contextlib import contextmanager
from .config import settings

os.makedirs(os.path.dirname(settings.database_path) or ".", exist_ok=True)

@contextmanager
def connect():
    con = sqlite3.connect(settings.database_path, timeout=20)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo TEXT NOT NULL,
            kind TEXT NOT NULL,
            content TEXT NOT NULL,
            source_task TEXT,
            confidence REAL NOT NULL DEFAULT 0.7,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_mem_repo ON memories(repo, created_at);
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            repo TEXT NOT NULL,
            request TEXT NOT NULL,
            generated_code TEXT,
            review TEXT,
            execution TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            chosen TEXT,
            rejected TEXT,
            rationale TEXT,
            source TEXT NOT NULL DEFAULT 'gemini_critic',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)
