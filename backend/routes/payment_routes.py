from flask import Blueprint
from controllers.payment_controller import create_order, verify_payment
from utils.jwt_handler import login_required

payment_bp = Blueprint('payment', __name__)
payment_bp.route('/create-order', methods=['POST'])(login_required(create_order))
payment_bp.route('/verify', methods=['POST'])(login_required(verify_payment))
