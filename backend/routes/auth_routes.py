from flask import Blueprint
from extensions import limiter
from controllers.auth_controller import login, register, refresh

auth_bp = Blueprint('auth', __name__)

auth_bp.route('/login', methods=['POST'])(limiter.limit('10 per minute')(login))
auth_bp.route('/register', methods=['POST'])(limiter.limit('5 per minute')(register))
auth_bp.route('/refresh', methods=['POST'])(limiter.limit('30 per minute')(refresh))
