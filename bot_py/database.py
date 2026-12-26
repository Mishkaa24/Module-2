import sqlite3
from datetime import datetime

DATABASE_FILE = "assistant.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()
    try:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                first_name TEXT,
                state TEXT DEFAULT 'idle',
                current_quest TEXT,
                current_riddle_question TEXT,
                current_riddle_answer TEXT,
                completed_quests INTEGER DEFAULT 0,
                solved_riddles INTEGER DEFAULT 0
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                item TEXT
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS quest_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                quest_text TEXT,
                completed_at TEXT
            )"""
        )
        connection.commit()
    finally:
        connection.close()


def get_or_create_user(user_id, first_name):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM users WHERE user_id = ?", (str(user_id),)
        ).fetchone()
        if row is None:
            connection.execute(
                "INSERT INTO users (user_id, first_name) VALUES (?, ?)",
                (str(user_id), first_name),
            )
            connection.commit()
            row = connection.execute(
                "SELECT * FROM users WHERE user_id = ?", (str(user_id),)
            ).fetchone()
        return dict(row)
    finally:
        connection.close()


def update_user(user_id, **fields):
    allowed_fields = {
        "first_name",
        "state",
        "current_quest",
        "current_riddle_question",
        "current_riddle_answer",
        "completed_quests",
        "solved_riddles",
    }
    if not fields:
        return
    if not fields.keys() <= allowed_fields:
        raise ValueError("Unsupported user field")

    assignments = ", ".join(f"{field} = ?" for field in fields)
    values = [*fields.values(), str(user_id)]
    connection = get_connection()
    try:
        connection.execute(
            f"UPDATE users SET {assignments} WHERE user_id = ?", values
        )
        connection.commit()
    finally:
        connection.close()


def add_inventory_item(user_id, item):
    connection = get_connection()
    try:
        connection.execute(
            """INSERT INTO inventory (user_id, item)
               SELECT ?, ? WHERE NOT EXISTS (
                   SELECT 1 FROM inventory WHERE user_id = ? AND item = ?
               )""",
            (str(user_id), item, str(user_id), item),
        )
        connection.commit()
    finally:
        connection.close()


def get_inventory(user_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT item FROM inventory WHERE user_id = ?", (str(user_id),)
        ).fetchall()
        return [row["item"] for row in rows]
    finally:
        connection.close()


def add_quest_history(user_id, quest_text):
    completed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    connection = get_connection()
    try:
        connection.execute(
            "INSERT INTO quest_history (user_id, quest_text, completed_at) VALUES (?, ?, ?)",
            (str(user_id), quest_text, completed_at),
        )
        connection.commit()
    finally:
        connection.close()


def get_quest_history(user_id):
    connection = get_connection()
    try:
        rows = connection.execute(
            """SELECT quest_text, completed_at FROM quest_history
               WHERE user_id = ? ORDER BY completed_at DESC""",
            (str(user_id),),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_all_users():
    connection = get_connection()
    try:
        rows = connection.execute("SELECT user_id, first_name FROM users").fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
