from flask import Blueprint
from controllers.product_controller import get_products, get_product, admin_get_products, admin_create_product
from utils.jwt_handler import optional_auth, login_required, admin_required

product_bp = Blueprint('products', __name__)
product_bp.route('/', methods=['GET'])(optional_auth(get_products))
product_bp.route('/<slug>', methods=['GET'])(optional_auth(get_product))
product_bp.route('/admin', methods=['GET'])(admin_required(admin_get_products))
product_bp.route('/admin', methods=['POST'])(admin_required(admin_create_product))
