import sqlite3
import os
from datetime import datetime

DB_NAME = "vision_board.db"
IMAGE_DIR = os.path.join("uploads", "images")
PLAN_DIR = os.path.join("uploads", "plans")

# Ensure upload directories exist
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(PLAN_DIR, exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Vision Board table
    c.execute("""
        CREATE TABLE IF NOT EXISTS vision_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            caption TEXT,
            category TEXT,
            image_path TEXT NOT NULL,
            created_at TEXT
        )
    """)

    # Goal Tracker table
    c.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            target_date TEXT,
            progress INTEGER DEFAULT 0,
            completed INTEGER DEFAULT 0
        )
    """)

    # Uploaded Study Plans table
    c.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            notes TEXT,
            file_path TEXT NOT NULL,
            file_name TEXT NOT NULL,
            uploaded_at TEXT
        )
    """)

    conn.commit()
    conn.close()


# --- Vision Board CRUD ---
def add_vision_item(title, caption, category, uploaded_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{timestamp}_{uploaded_file.name}"
    file_path = os.path.join(IMAGE_DIR, safe_name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO vision_items (title, caption, category, image_path, created_at) VALUES (?, ?, ?, ?, ?)",
        (title, caption, category, file_path, datetime.now().strftime("%Y-%m-%d")),
    )
    conn.commit()
    conn.close()


def get_vision_items():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, title, caption, category, image_path, created_at FROM vision_items ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def delete_vision_item(item_id, image_path):
    if os.path.exists(image_path):
        os.remove(image_path)
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM vision_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()


# --- Goals CRUD ---
def add_goal(title, category, target_date):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO goals (title, category, target_date, progress, completed) VALUES (?, ?, ?, 0, 0)",
        (title, category, str(target_date)),
    )
    conn.commit()
    conn.close()


def get_goals():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, title, category, target_date, progress, completed FROM goals ORDER BY completed ASC, id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def update_goal(goal_id, progress, completed):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE goals SET progress = ?, completed = ? WHERE id = ?",
        (progress, int(completed), goal_id),
    )
    conn.commit()
    conn.close()


def delete_goal(goal_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
    conn.commit()
    conn.close()


# --- Study Plans CRUD ---
def add_study_plan(title, notes, uploaded_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{timestamp}_{uploaded_file.name}"
    file_path = os.path.join(PLAN_DIR, safe_name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO study_plans (title, notes, file_path, file_name, uploaded_at) VALUES (?, ?, ?, ?, ?)",
        (title, notes, file_path, uploaded_file.name, datetime.now().strftime("%Y-%m-%d")),
    )
    conn.commit()
    conn.close()


def get_study_plans():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id, title, notes, file_path, file_name, uploaded_at FROM study_plans ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def delete_study_plan(plan_id, file_path):
    if os.path.exists(file_path):
        os.remove(file_path)
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM study_plans WHERE id = ?", (plan_id,))
    conn.commit()
    conn.close()