import os
import sqlite3
from models import Question

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.isolation_level = None
    conn.row_factory = sqlite3.Row
    return conn


def init_question_table() -> None:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS Question (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                text TEXT NOT NULL,
                image TEXT NOT NULL
            )
            """
        )
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def insert_question(question: Question) -> int:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            """
            INSERT INTO Question (position, title, text, image)
            VALUES (?, ?, ?, ?)
            """,
            (question.position, question.title, question.text, question.image),
        )
        question_id = cur.lastrowid
        cur.execute("commit")
        return question_id
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def get_question_by_id(question_id: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id, position, title, text, image
            FROM Question
            WHERE id = ?
            """,
            (question_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return Question(
            question_id=row["id"],
            position=row["position"],
            title=row["title"],
            text=row["text"],
            image=row["image"],
            possible_answers=[],
        )
    finally:
        conn.close()
