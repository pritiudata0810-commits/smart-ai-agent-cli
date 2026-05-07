import sqlite3
from datetime import datetime

DB_PATH = "agent_data.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            field TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS work_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'pending',
            blockers TEXT,
            solution TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_name) REFERENCES projects(name)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS communications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            message TEXT NOT NULL,
            comm_type TEXT DEFAULT 'note',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_name) REFERENCES projects(name)
        )
    """)

    conn.commit()
    conn.close()

# ── Projects ────────────────────────────────

def create_project(name, description="", field=""):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO projects (name, description, field) VALUES (?, ?, ?)",
            (name, description, field)
        )
        conn.commit()
        return True, None
    except sqlite3.IntegrityError:
        return False, f"Project '{name}' already exists."
    finally:
        conn.close()

def get_all_projects():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_project(name):
    conn = get_connection()
    row = conn.execute("SELECT * FROM projects WHERE name = ?", (name,)).fetchone()
    conn.close()
    return dict(row) if row else None

def update_project_status(name, status):
    conn = get_connection()
    conn.execute("UPDATE projects SET status = ? WHERE name = ?", (status, name))
    conn.commit()
    conn.close()

# ── Work Items ────────────────────────────────

def create_work_item(project_name, title, description=""):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "INSERT INTO work_items (project_name, title, description, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (project_name, title, description, now, now)
    )
    conn.commit()
    conn.close()

def get_work_items(project_name):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM work_items WHERE project_name = ? ORDER BY created_at DESC",
        (project_name,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def update_work_item_status(project_name, title, status):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE work_items SET status = ?, updated_at = ? WHERE project_name = ? AND title = ?",
        (status, now, project_name, title)
    )
    conn.commit()
    conn.close()

def add_blocker(project_name, title, blocker):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE work_items SET blockers = ?, updated_at = ? WHERE project_name = ? AND title = ?",
        (blocker, now, project_name, title)
    )
    conn.commit()
    conn.close()

def add_solution(project_name, title, solution):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE work_items SET solution = ?, updated_at = ? WHERE project_name = ? AND title = ?",
        (solution, now, project_name, title)
    )
    conn.commit()
    conn.close()

# ── Communications ────────────────────────────────

def add_communication(project_name, message, comm_type="note"):
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "INSERT INTO communications (project_name, message, comm_type, created_at) VALUES (?, ?, ?, ?)",
        (project_name, message, comm_type, now)
    )
    conn.commit()
    conn.close()

def get_communications(project_name):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM communications WHERE project_name = ? ORDER BY created_at DESC",
        (project_name,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]