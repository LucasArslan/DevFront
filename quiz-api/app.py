import hashlib
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import JwtError, build_token, decode_token
from models import Question
from database import (
    create_participation,
    delete_all_participations,
    delete_all_questions,
    delete_question_by_id,
    get_question_by_id,
    get_question_by_position,
    get_quiz_info,
    init_db,
    insert_question,
    rebuild_db,
    update_question,
)

app = Flask(__name__)
CORS(app)

# Limite d'éco-conception du cahier des charges : 1 Mo max par requête
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

# Hash MD5 du mot de passe administrateur (évite de le stocker en clair)
ADMIN_PASSWORD_MD5 = "d278077bbfe7285a144d4b5b11adb9cf"

init_db()


def check_admin_auth():
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return False

    token = auth_header
    if token.startswith("Bearer "):
        token = token.split(" ", 1)[1].strip()

    if not token:
        return False

    try:
        decode_token(token)
        return True
    except JwtError:
        return False


@app.route("/")
def hello_world():
    x = "world"
    return f"Hello, {x}"


@app.route("/quiz-info", methods=["GET"])
def GetQuizInfo():
    return get_quiz_info(), 200


@app.route("/login", methods=["POST"])
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("password"), str):
        return "Unauthorized", 401

    password_hash = hashlib.md5(
        payload["password"].encode("utf-8")).hexdigest()
    if password_hash == ADMIN_PASSWORD_MD5:
        return {"token": build_token()}, 200

    return "Unauthorized", 401


@app.route("/questions", methods=["POST"])
def add_question():
    if not check_admin_auth():
        return "Unauthorized", 401

    payload = request.get_json(silent=True)
    try:
        question = Question.from_json(payload)
        question_id = insert_question(question)
    except (KeyError, ValueError):
        return "Bad Request", 400

    return {"id": question_id}, 200


@app.route("/questions", methods=["GET"])
def get_question_by_pos():
    position = request.args.get("position", type=int)
    if position is None:
        return "Bad Request", 400

    question = get_question_by_position(position)
    if question is None:
        return "Not Found", 404

    return question.to_json(), 200


@app.route("/questions/all", methods=["DELETE"])
def remove_all_questions():
    if not check_admin_auth():
        return "Unauthorized", 401

    delete_all_questions()
    return "", 204


@app.route("/questions/<int:question_id>", methods=["GET"])
def get_question(question_id):
    question = get_question_by_id(question_id)
    if question is None:
        return "Not Found", 404

    return question.to_json(), 200


@app.route("/questions/<int:question_id>", methods=["PUT"])
def modify_question(question_id):
    if not check_admin_auth():
        return "Unauthorized", 401

    payload = request.get_json(silent=True)
    try:
        updated_question = Question.from_json(payload)
        updated = update_question(question_id, updated_question)
    except (KeyError, ValueError):
        return "Bad Request", 400

    if not updated:
        return "Not Found", 404

    return "", 204


@app.route("/questions/<int:question_id>", methods=["DELETE"])
def remove_question(question_id):
    if not check_admin_auth():
        return "Unauthorized", 401

    deleted = delete_question_by_id(question_id)
    if not deleted:
        return "Not Found", 404

    return "", 204


@app.route("/participations", methods=["POST"])
def submit_participation():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return "Bad Request", 400

    player_name = payload.get("playerName", payload.get("player_name"))
    answers = payload.get("answers")

    try:
        result = create_participation(player_name, answers)
    except ValueError:
        return "Bad Request", 400

    return result, 200


@app.route("/participations/all", methods=["DELETE"])
def remove_all_participations():
    if not check_admin_auth():
        return "Unauthorized", 401

    delete_all_participations()
    return "", 204


@app.route("/rebuild-db", methods=["POST"])
def rebuild_database():
    if not check_admin_auth():
        return "Unauthorized", 401

    rebuild_db()
    return "Ok", 200


if __name__ == "__main__":
    app.run()
