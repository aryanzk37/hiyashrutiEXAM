import sqlite3
from datetime import datetime

DATABASE_PATH = "hiyashruti.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS love_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM love_messages")
    if cursor.fetchone()[0] == 0:
        default_message = (
            "My dearest Hiyashruti, every moment with you feels like a beautiful dream. "
            "You are not just my love, but my inspiration. As you chase your dreams of "
            "becoming an incredible lawyer, know that I am always cheering for you, "
            "believing in you, and loving you more than words could ever express. "
            "You've got this, my brilliant queen. Now go show the world what an amazing "
            "law student you are! I love you to the moon and back. Forever yours, with all my heart."
        )
        cursor.execute(
            "INSERT INTO love_messages (message) VALUES (?)", (default_message,)
        )
        conn.commit()

    conn.close()


def get_love_message():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT message FROM love_messages ORDER BY updated_at DESC LIMIT 1"
    )
    row = cursor.fetchone()
    conn.close()

    if row:
        return row["message"]
    return None


def update_love_message(new_message):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE love_messages SET message = ?, updated_at = ? WHERE id = 1",
        (new_message, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()