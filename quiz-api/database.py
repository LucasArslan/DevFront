import os
import sqlite3
from datetime import datetime
from models import Participation, PossibleAnswer, Question

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")


def get_db_connection():
    # isolation_level = None pour gérer manuellement les transactions (begin / commit / rollback)
    conn = sqlite3.connect(DB_PATH)
    conn.isolation_level = None
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables(cursor):
    cursor.execute(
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
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS PossibleAnswer (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id INTEGER NOT NULL,
            answer_order INTEGER NOT NULL,
            text TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            FOREIGN KEY (question_id) REFERENCES Question(id) ON DELETE CASCADE
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS Participation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            date TEXT NOT NULL
        )
        """
    )


def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        create_tables(cur)
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def rebuild_db():
    # Réinitialise complètement le schéma SQLite à vide
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("DROP TABLE IF EXISTS PossibleAnswer")
        cur.execute("DROP TABLE IF EXISTS Participation")
        cur.execute("DROP TABLE IF EXISTS Question")
        create_tables(cur)
        cur.execute("commit")
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def get_answers_for_question(cursor, question_id):
    cursor.execute(
        """
        SELECT id, text, is_correct
        FROM PossibleAnswer
        WHERE question_id = ?
        ORDER BY answer_order ASC, id ASC
        """,
        (question_id,)
    )
    answers = []
    for row in cursor.fetchall():
        answers.append(
            PossibleAnswer(
                text=row["text"],
                is_correct=bool(row["is_correct"]),
                answer_id=row["id"]
            )
        )
    return answers


def save_answers_for_question(cursor, question_id, answers):
    for index, answer in enumerate(answers):
        cursor.execute(
            """
            INSERT INTO PossibleAnswer (question_id, answer_order, text, is_correct)
            VALUES (?, ?, ?, ?)
            """,
            (question_id, index, answer.text, 1 if answer.is_correct else 0)
        )


def get_quiz_info():
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS total FROM Question")
        size = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT id, player_name, score, date
            FROM Participation
            ORDER BY score DESC, id ASC
            """
        )
        scores = []
        for row in cur.fetchall():
            participation = Participation(
                player_name=row["player_name"],
                score=row["score"],
                date=row["date"],
                participation_id=row["id"]
            )
            scores.append(participation.to_json())

        return {"size": size, "scores": scores}
    finally:
        conn.close()


def insert_question(question):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("SELECT COUNT(*) AS total FROM Question")
        current_count = cur.fetchone()["total"]

        # La position ne peut pas dépasser le nombre de questions + 1
        if question.position < 1 or question.position > current_count + 1:
            raise ValueError("Position de question hors limites")

        # Si la position est déjà occupée, on décale les questions suivantes de +1
        if question.position <= current_count:
            cur.execute(
                "UPDATE Question SET position = position + 1 WHERE position >= ?",
                (question.position,)
            )

        cur.execute(
            """
            INSERT INTO Question (position, title, text, image)
            VALUES (?, ?, ?, ?)
            """,
            (question.position, question.title, question.text, question.image)
        )
        question_id = cur.lastrowid
        save_answers_for_question(cur, question_id, question.possible_answers)

        cur.execute("commit")
        return question_id
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def get_question_by_id(question_id):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, position, title, text, image FROM Question WHERE id = ?",
            (question_id,)
        )
        row = cur.fetchone()
        if row is None:
            return None

        answers = get_answers_for_question(cur, row["id"])
        return Question(
            title=row["title"],
            text=row["text"],
            image=row["image"],
            position=row["position"],
            possible_answers=answers,
            question_id=row["id"]
        )
    finally:
        conn.close()


def get_question_by_position(position):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id, position, title, text, image FROM Question WHERE position = ?",
            (position,)
        )
        row = cur.fetchone()
        if row is None:
            return None

        answers = get_answers_for_question(cur, row["id"])
        return Question(
            title=row["title"],
            text=row["text"],
            image=row["image"],
            position=row["position"],
            possible_answers=answers,
            question_id=row["id"]
        )
    finally:
        conn.close()


def update_question(question_id, updated_question):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            "SELECT id, position FROM Question WHERE id = ?", (question_id,))
        existing = cur.fetchone()
        if existing is None:
            cur.execute("rollback")
            return False

        cur.execute("SELECT COUNT(*) AS total FROM Question")
        current_count = cur.fetchone()["total"]
        if updated_question.position < 1 or updated_question.position > current_count:
            raise ValueError("Nouvelle position hors limites")

        old_pos = existing["position"]
        new_pos = updated_question.position

        # Réorganisation des positions intermédiaires en cas de changement de place
        if new_pos < old_pos:
            cur.execute(
                "UPDATE Question SET position = position + 1 WHERE position >= ? AND position < ?",
                (new_pos, old_pos)
            )
        elif new_pos > old_pos:
            cur.execute(
                "UPDATE Question SET position = position - 1 WHERE position > ? AND position <= ?",
                (old_pos, new_pos)
            )

        cur.execute(
            """
            UPDATE Question
            SET position = ?, title = ?, text = ?, image = ?
            WHERE id = ?
            """,
            (new_pos, updated_question.title, updated_question.text,
             updated_question.image, question_id)
        )

        # Remplacement des réponses associées
        cur.execute(
            "DELETE FROM PossibleAnswer WHERE question_id = ?", (question_id,))
        save_answers_for_question(
            cur, question_id, updated_question.possible_answers)

        cur.execute("commit")
        return True
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_question_by_id(question_id):
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute(
            "SELECT id, position FROM Question WHERE id = ?", (question_id,))
        existing = cur.fetchone()
        if existing is None:
            cur.execute("rollback")
            return False

        deleted_pos = existing["position"]
        cur.execute(
            "DELETE FROM PossibleAnswer WHERE question_id = ?", (question_id,))
        cur.execute("DELETE FROM Question WHERE id = ?", (question_id,))

        # Resserre les positions des questions situées après celle supprimée
        cur.execute(
            "UPDATE Question SET position = position - 1 WHERE position > ?",
            (deleted_pos,)
        )

        cur.execute("commit")
        return True
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_all_questions():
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


def create_participation(player_name, answers):
    if not isinstance(player_name, str) or not isinstance(answers, list):
        raise ValueError("Données de participation invalides")

    for choice in answers:
        if type(choice) is not int:
            raise ValueError(
                "Les réponses doivent être des positions entières")

    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("begin")
        cur.execute("SELECT id, position FROM Question ORDER BY position ASC")
        questions = cur.fetchall()

        if len(answers) != len(questions):
            raise ValueError(
                "Le nombre de réponses ne correspond pas au nombre de questions")

        score = 0
        answers_summaries = []

        for question_row, chosen_position in zip(questions, answers):
            possible_answers = get_answers_for_question(
                cur, question_row["id"])

            correct_position = 0
            for index, ans in enumerate(possible_answers, start=1):
                if ans.is_correct:
                    correct_position = index
                    break

            was_correct = (chosen_position == correct_position)
            if was_correct:
                score += 1

            answers_summaries.append({
                "correctAnswerPosition": correct_position,
                "wasCorrect": was_correct
            })

        formatted_date = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        cur.execute(
            "INSERT INTO Participation (player_name, score, date) VALUES (?, ?, ?)",
            (player_name, score, formatted_date)
        )
        cur.execute("commit")

        return {
            "answersSummaries": answers_summaries,
            "playerName": player_name,
            "score": score
        }
    except Exception:
        cur.execute("rollback")
        raise
    finally:
        conn.close()


def delete_all_participations():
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


if __name__ == "__main__":
    rebuild_db()
