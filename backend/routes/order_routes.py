from flask import Blueprint
from controllers.order_controller import get_my_orders, create_order, get_dashboard_stats
from utils.jwt_handler import login_required, admin_required

order_bp = Blueprint('orders', __name__)
order_bp.route('/', methods=['GET'])(login_required(get_my_orders))
order_bp.route('/', methods=['POST'])(login_required(create_order))
order_bp.route('/stats', methods=['GET'])(admin_required(get_dashboard_stats))
