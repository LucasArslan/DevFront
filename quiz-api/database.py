from datetime import datetime
import os
import sqlite3
from models import ParticipationResult, PossibleAnswer, Question

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.isolation_level = None
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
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
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS PossibleAnswer (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                answer_order INTEGER NOT NULL,
                text TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                FOREIGN KEY (question_id) REFERENCES Question(id)
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS Participation (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL,
                date TEXT NOT NULL
            )
            """
        )
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def _fetch_answers_for_question(cur: sqlite3.Cursor, question_id: int) -> list:
    cur.execute(
        """
        SELECT id, text, is_correct
        FROM PossibleAnswer
        WHERE question_id = ?
        ORDER BY answer_order ASC, id ASC
        """,
        (question_id,),
    )
    return [
        PossibleAnswer(
            answer_id=row["id"],
            text=row["text"],
            is_correct=bool(row["is_correct"]),
        )
        for row in cur.fetchall()
    ]


def _insert_answers_for_question(
    cur: sqlite3.Cursor, question_id: int, answers: list
) -> None:
    for idx, ans in enumerate(answers):
        cur.execute(
            """
            INSERT INTO PossibleAnswer (question_id, answer_order, text, is_correct)
            VALUES (?, ?, ?, ?)
            """,
            (question_id, idx, ans.text, 1 if ans.is_correct else 0),
        )


def get_quiz_info() -> dict:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS cnt FROM Question")
        size = cur.fetchone()["cnt"]

        cur.execute(
            """
            SELECT id, player_name, score, date
            FROM Participation
            ORDER BY score DESC, id ASC
            """
        )
        scores = [
            ParticipationResult(
                participation_id=row["id"],
                player_name=row["player_name"],
                score=row["score"],
                date=row["date"],
            ).to_json()
            for row in cur.fetchall()
        ]
        return {"size": size, "scores": scores}
    finally:
        conn.close()


def insert_question(question: Question) -> int:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("SELECT COUNT(*) AS cnt FROM Question")
        count = cur.fetchone()["cnt"]

        if question.position < 1 or question.position > count + 1:
            raise ValueError("Invalid question position")

        if question.position <= count:
            cur.execute(
                "UPDATE Question SET position = position + 1 WHERE position >= ?",
                (question.position,),
            )

        cur.execute(
            """
            INSERT INTO Question (position, title, text, image)
            VALUES (?, ?, ?, ?)
            """,
            (question.position, question.title, question.text, question.image),
        )
        question_id = cur.lastrowid
        _insert_answers_for_question(cur, question_id, question.possible_answers)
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
        answers = _fetch_answers_for_question(cur, row["id"])
        return Question(
            question_id=row["id"],
            position=row["position"],
            title=row["title"],
            text=row["text"],
            image=row["image"],
            possible_answers=answers,
        )
    finally:
        conn.close()


def get_question_by_position(position: int):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id, position, title, text, image
            FROM Question
            WHERE position = ?
            """,
            (position,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        answers = _fetch_answers_for_question(cur, row["id"])
        return Question(
            question_id=row["id"],
            position=row["position"],
            title=row["title"],
            text=row["text"],
            image=row["image"],
            possible_answers=answers,
        )
    finally:
        conn.close()


def update_question(question_id: int, updated: Question) -> bool:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            "SELECT id, position FROM Question WHERE id = ?",
            (question_id,),
        )
        existing = cur.fetchone()
        if existing is None:
            cur.execute("rollback")
            return False

        cur.execute("SELECT COUNT(*) AS cnt FROM Question")
        count = cur.fetchone()["cnt"]
        if updated.position < 1 or updated.position > count:
            raise ValueError("Invalid question position")

        old_pos = existing["position"]
        new_pos = updated.position

        if new_pos < old_pos:
            cur.execute(
                """
                UPDATE Question
                SET position = position + 1
                WHERE position >= ? AND position < ?
                """,
                (new_pos, old_pos),
            )
        elif new_pos > old_pos:
            cur.execute(
                """
                UPDATE Question
                SET position = position - 1
                WHERE position > ? AND position <= ?
                """,
                (old_pos, new_pos),
            )

        cur.execute(
            """
            UPDATE Question
            SET position = ?, title = ?, text = ?, image = ?
            WHERE id = ?
            """,
            (new_pos, updated.title, updated.text, updated.image, question_id),
        )

        cur.execute(
            "DELETE FROM PossibleAnswer WHERE question_id = ?",
            (question_id,),
        )
        _insert_answers_for_question(cur, question_id, updated.possible_answers)
        cur.execute("commit")
        return True
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_question_by_id(question_id: int) -> bool:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            "SELECT id, position FROM Question WHERE id = ?",
            (question_id,),
        )
        existing = cur.fetchone()
        if existing is None:
            cur.execute("rollback")
            return False

        deleted_pos = existing["position"]
        cur.execute(
            "DELETE FROM PossibleAnswer WHERE question_id = ?",
            (question_id,),
        )
        cur.execute("DELETE FROM Question WHERE id = ?", (question_id,))
        cur.execute(
            "UPDATE Question SET position = position - 1 WHERE position > ?",
            (deleted_pos,),
        )
        cur.execute("commit")
        return True
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_all_questions() -> None:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("DELETE FROM PossibleAnswer")
        cur.execute("DELETE FROM Question")
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def create_participation(player_name: str, answers: list) -> dict:
    if not isinstance(player_name, str) or not isinstance(answers, list):
        raise ValueError("Invalid participation payload")
    if any(not isinstance(a, int) or isinstance(a, bool) for a in answers):
        raise ValueError("Answers must be integer positions")

    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            """
            SELECT id, position, title, text, image
            FROM Question
            ORDER BY position ASC
            """
        )
        question_rows = cur.fetchall()
        if len(answers) != len(question_rows):
            raise ValueError("Answer count does not match quiz size")

        score = 0
        answers_summaries = []
        for q_row, chosen_pos in zip(question_rows, answers):
            possible_answers = _fetch_answers_for_question(cur, q_row["id"])
            correct_pos = next(
                (
                    idx + 1
                    for idx, ans in enumerate(possible_answers)
                    if ans.is_correct
                ),
                0,
            )
            was_correct = chosen_pos == correct_pos
            if was_correct:
                score += 1
            answers_summaries.append(
                {
                    "correctAnswerPosition": correct_pos,
                    "wasCorrect": was_correct,
                }
            )

        now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        cur.execute(
            """
            INSERT INTO Participation (player_name, score, date)
            VALUES (?, ?, ?)
            """,
            (player_name, score, now_str),
        )
        cur.execute("commit")
        return {
            "answersSummaries": answers_summaries,
            "playerName": player_name,
            "score": score,
        }
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_all_participations() -> None:
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("DELETE FROM Participation")
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()
