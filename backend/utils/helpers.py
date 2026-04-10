import bcrypt
from flask import has_app_context, current_app


def hash_password(plain: str) -> str:
    rounds = 12
    if has_app_context():
        rounds = int(current_app.config.get('BCRYPT_ROUNDS', 12))
    salt = bcrypt.gensalt(rounds=rounds)
    return bcrypt.hashpw(plain.encode('utf-8'), salt).decode('utf-8')


def verify_password(plain: str, hashed: str) -> bool:
    if not plain or not hashed:
        return False
    try:
        return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except (ValueError, TypeError):
        return False
def success_response(data=None, message="Success", status=200):
    from flask import jsonify
    return jsonify({"success": True, "data": data, "message": message}), status
def error_response(message="Error", status=400):
    from flask import jsonify
    body = {"success": False}
    if isinstance(message, dict):
        body["errors"] = message
        body["message"] = "Validation failed"
    else:
        body["message"] = message
    return jsonify(body), status
