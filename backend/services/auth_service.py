import jwt
from flask import current_app
from extensions import db
from models.user import User
from utils.jwt_handler import generate_access_token, generate_refresh_token, decode_refresh_token

class AuthService:
    @staticmethod
    def login_user(email, password):
        email = email.strip().lower()
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.is_active:
            return None, "Invalid credentials"
            
        if not user.check_password(password):
            return None, "Invalid credentials"
            
        return AuthService._generate_auth_payload(user), None

    @staticmethod
    def register_user(name, email, password, phone=None):
        email = email.strip().lower()
        if User.query.filter_by(email=email).first():
            return None, "Email already registered"

        user = User(
            name=name.strip(),
            email=email,
            phone=(phone or '').strip() or None
        )
        user.set_password(password)
        db.session.add(user)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return None, str(e)
            
        return AuthService._generate_auth_payload(user), None

    @staticmethod
    def refresh_token(refresh_token):
        try:
            payload = decode_refresh_token(refresh_token)
        except jwt.ExpiredSignatureError:
            return None, "Refresh token expired"
        except jwt.InvalidTokenError:
            return None, "Invalid refresh token"

        user = db.session.get(User, payload['user_id'])
        if not user or not user.is_active:
            return None, "Unauthorized"

        return {
            'access_token': generate_access_token(user.id, user.role),
            'refresh_token': generate_refresh_token(user.id),
            'token_type': 'Bearer',
            'expires_in': int(current_app.config['JWT_ACCESS_EXPIRES_MINUTES']) * 60
        }, None

    @staticmethod
    def _generate_auth_payload(user):
        access = generate_access_token(user.id, user.role)
        refresh = generate_refresh_token(user.id)
        exp_sec = int(current_app.config['JWT_ACCESS_EXPIRES_MINUTES']) * 60
        return {
            'access_token': access,
            'refresh_token': refresh,
            'token': access,
            'token_type': 'Bearer',
            'expires_in': exp_sec,
            'user': user.to_dict(),
        }
