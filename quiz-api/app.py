import hashlib
import hmac
from flask import Flask, request
from flask_cors import CORS
from jwt_utils import build_token

app = Flask(__name__)
CORS(app)

ADMIN_PASSWORD_MD5 = "3653ddb4358ef685730f93602e50508f"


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


if __name__ == "__main__":
    app.run()
