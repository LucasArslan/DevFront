import hashlib
import hmac
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import JwtError, build_token, decode_token
from models import Question
from database import insert_question

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD_MD5 = "3653ddb4358ef685730f93602e50508f"


def is_authorized() -> bool:
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return False
    token = auth_header.removeprefix('Bearer ').strip()
    if not token:
        return False
    try:
        decode_token(token)
        return True
    except JwtError:
        return False


@app.route('/')
def hello_world():
    x = 'world'
    return f"Hello, {x}"


@app.route('/quiz-info', methods=['GET'])
def GetQuizInfo():
    return {"size": 0, "scores": []}, 200


@app.route('/login', methods=['POST'])
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return 'Unauthorized', 401

    tried_password = payload.get('password')
    if not isinstance(tried_password, str):
        return 'Unauthorized', 401

    tried_hash = hashlib.md5(tried_password.encode('utf-8')).hexdigest()
    if hmac.compare_digest(tried_hash, ADMIN_PASSWORD_MD5):
        return {"token": build_token()}, 200

    return 'Unauthorized', 401


@app.route('/questions', methods=['POST'])
def add_question():
    if not is_authorized():
        return 'Unauthorized', 401

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return 'Bad Request', 400

    try:
        question = Question.from_json(payload)
    except KeyError:
        return 'Bad Request', 400

    question_id = insert_question(question)
    return {"id": question_id}, 200


if __name__ == "__main__":
    app.run()
