import datetime
import jwt
from functools import wraps
from flask import request, current_app, jsonify

TOKEN_USE_ACCESS = 'access'
TOKEN_USE_REFRESH = 'refresh'


def _access_secret():
    return current_app.config['JWT_SECRET']


def _refresh_secret():
    return current_app.config['JWT_REFRESH_SECRET']


def generate_access_token(user_id, role='user'):
    now = datetime.datetime.utcnow()
    minutes = int(current_app.config.get('JWT_ACCESS_EXPIRES_MINUTES', 15))
    exp = now + datetime.timedelta(minutes=minutes)
    payload = {
        'user_id': user_id,
        'role': role,
        'token_use': TOKEN_USE_ACCESS,
        'exp': exp,
        'iat': now,
    }
    return jwt.encode(payload, _access_secret(), algorithm='HS256')


def generate_refresh_token(user_id):
    now = datetime.datetime.utcnow()
    days = int(current_app.config.get('JWT_REFRESH_EXPIRES_DAYS', 7))
    exp = now + datetime.timedelta(days=days)
    payload = {
        'user_id': user_id,
        'token_use': TOKEN_USE_REFRESH,
        'exp': exp,
        'iat': now,
    }
    return jwt.encode(payload, _refresh_secret(), algorithm='HS256')


def decode_access_token(token):
    payload = jwt.decode(
        token,
        _access_secret(),
        algorithms=['HS256'],
        options={'require': ['exp']},
    )
    if payload.get('token_use') != TOKEN_USE_ACCESS:
        raise jwt.InvalidTokenError('Not an access token')
    return payload


def decode_refresh_token(token):
    payload = jwt.decode(
        token,
        _refresh_secret(),
        algorithms=['HS256'],
        options={'require': ['exp']},
    )
    if payload.get('token_use') != TOKEN_USE_REFRESH:
        raise jwt.InvalidTokenError('Not a refresh token')
    return payload


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return jsonify({'success': False, 'message': 'Token missing'}), 401
        try:
            kwargs['current_user'] = decode_access_token(auth.split(' ', 1)[1].strip())
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return jsonify({'success': False, 'message': 'Token missing'}), 401
        try:
            payload = decode_access_token(auth.split(' ', 1)[1].strip())
            if payload.get('role') != 'admin':
                return jsonify({'success': False, 'message': 'Admin access required'}), 403
            kwargs['current_user'] = payload
        except jwt.ExpiredSignatureError:
            return jsonify({'success': False, 'message': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'success': False, 'message': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated


def optional_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        kwargs['current_user'] = None
        auth = request.headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            try:
                kwargs['current_user'] = decode_access_token(auth.split(' ', 1)[1].strip())
            except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
                pass
        return f(*args, **kwargs)
    return decorated
