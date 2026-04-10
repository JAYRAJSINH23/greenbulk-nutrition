import os

files = {
    'backend/app.py': '''# ============================================================
# GreenBulk Nutrition - Flask App Entry Point (app.py)
# ============================================================
from flask import Flask, jsonify
from extensions import db
from flask_cors import CORS
from config import get_config

app = Flask(__name__)
app.config.from_object(get_config())

db.init_app(app)
CORS(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)

from routes.auth_routes    import auth_bp
from routes.product_routes import product_bp
from routes.order_routes   import order_bp
from routes.payment_routes import payment_bp

app.register_blueprint(auth_bp,    url_prefix='/api/auth')
app.register_blueprint(product_bp, url_prefix='/api/products')
app.register_blueprint(order_bp,   url_prefix='/api/orders')
app.register_blueprint(payment_bp, url_prefix='/api/payment')

@app.route('/')
def index():
    return jsonify({
        'status': 'running',
        'app': 'GreenBulk Nutrition API',
        'version': '1.0.0',
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])
''',

    'backend/config.py': '''import os
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'greenbulk-super-secret-key-change-in-production')
    JWT_SECRET = os.environ.get('JWT_SECRET', 'greenbulk-jwt-secret-change-in-production')
    JWT_EXPIRY_HOURS = 24
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    RAZORPAY_KEY_ID = os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_XXXXXXXXXX')
    RAZORPAY_KEY_SECRET = os.environ.get('RAZORPAY_KEY_SECRET', 'your_razorpay_secret')
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5500', 'http://127.0.0.1:5500']
    DEBUG = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'

class ProductionConfig(Config):
    DEBUG = False

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = False

def get_config():
    env = os.environ.get('FLASK_ENV', 'development')
    return ProductionConfig if env == 'production' else DevelopmentConfig
''',

    'backend/extensions.py': '''from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
''',

    'backend/models/__init__.py': '''from .user    import User
from .product import Product, ProductImage, ProductVariant, Review, Wishlist
from .order   import Order, OrderItem, Coupon

__all__ = [
    'User',
    'Product', 'ProductImage', 'ProductVariant', 'Review', 'Wishlist',
    'Order', 'OrderItem', 'Coupon',
]
''',

    'backend/models/user.py': '''from extensions import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'

    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(150), unique=True, nullable=False, index=True)
    phone      = db.Column(db.String(20))
    password   = db.Column(db.String(255), nullable=False)
    role       = db.Column(db.String(20), default='user')
    avatar     = db.Column(db.String(255))
    is_active  = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    orders   = db.relationship('Order', backref='user', lazy='dynamic')
    wishlist = db.relationship('Wishlist', backref='user', lazy='dynamic')

    @property
    def is_admin(self):
        return self.role == 'admin'

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'email': self.email,
            'phone': self.phone, 'role': self.role, 'avatar': self.avatar,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
''',

    'backend/models/product.py': '''from extensions import db
from datetime import datetime

class Product(db.Model):
    __tablename__ = 'products'
    id             = db.Column(db.Integer, primary_key=True)
    name           = db.Column(db.String(255), nullable=False)
    slug           = db.Column(db.String(255), unique=True, nullable=False, index=True)
    short_desc     = db.Column(db.String(500))
    description    = db.Column(db.Text)
    category_slug  = db.Column(db.String(100), index=True)
    price          = db.Column(db.Numeric(10, 2), nullable=False)
    original_price = db.Column(db.Numeric(10, 2))
    stock          = db.Column(db.Integer, default=0)
    sku            = db.Column(db.String(100), unique=True)
    badge          = db.Column(db.String(50))
    status         = db.Column(db.String(20), default='published', index=True)
    is_featured    = db.Column(db.Boolean, default=False, index=True)
    rating         = db.Column(db.Numeric(3, 2), default=0)
    review_count   = db.Column(db.Integer, default=0)
    main_image     = db.Column(db.String(500))
    tags           = db.Column(db.Text)
    meta_title     = db.Column(db.String(255))
    meta_desc      = db.Column(db.String(500))
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at     = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    images = db.relationship('ProductImage', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    variants = db.relationship('ProductVariant', backref='product', lazy='dynamic', cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='product', lazy='dynamic')

    def to_dict(self, full=False):
        d = {
            'id': self.id, 'name': self.name, 'slug': self.slug, 'price': float(self.price),
            'short_desc': self.short_desc, 'category': self.category_slug, 'stock': self.stock,
            'original_price': float(self.original_price or self.price), 'main_image': self.main_image,
            'status': self.status, 'badge': self.badge, 'rating': float(self.rating),
            'review_count': self.review_count, 'is_featured': self.is_featured
        }
        if full:
            d['description'] = self.description
        return d

class ProductImage(db.Model):
    __tablename__ = 'product_images'
    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    url        = db.Column(db.String(500), nullable=False)
    alt_text   = db.Column(db.String(255))
    sort_order = db.Column(db.Integer, default=0)
    is_main    = db.Column(db.Boolean, default=False)

class ProductVariant(db.Model):
    __tablename__ = 'product_variants'
    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    name       = db.Column(db.String(100), nullable=False)
    price      = db.Column(db.Numeric(10, 2))
    stock      = db.Column(db.Integer, default=0)

class Review(db.Model):
    __tablename__ = 'reviews'
    id          = db.Column(db.Integer, primary_key=True)
    product_id  = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    rating      = db.Column(db.SmallInteger, nullable=False)
    title       = db.Column(db.String(255))
    body        = db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

class Wishlist(db.Model):
    __tablename__ = 'wishlist'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
''',

    'backend/models/order.py': '''from extensions import db
from datetime import datetime

class Order(db.Model):
    __tablename__ = 'orders'
    id                  = db.Column(db.Integer, primary_key=True)
    order_number        = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id             = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    ship_name           = db.Column(db.String(100), nullable=False)
    ship_phone          = db.Column(db.String(20), nullable=False)
    ship_line1          = db.Column(db.String(255), nullable=False)
    ship_line2          = db.Column(db.String(255))
    ship_city           = db.Column(db.String(100), nullable=False)
    ship_state          = db.Column(db.String(100), nullable=False)
    ship_pincode        = db.Column(db.String(10), nullable=False)
    subtotal            = db.Column(db.Numeric(10, 2), nullable=False)
    discount_amount     = db.Column(db.Numeric(10, 2), default=0)
    coupon_code         = db.Column(db.String(50))
    shipping_charge     = db.Column(db.Numeric(10, 2), default=0)
    total               = db.Column(db.Numeric(10, 2), nullable=False)
    status              = db.Column(db.String(20), default='pending')
    payment_method      = db.Column(db.String(20), nullable=False)
    payment_status      = db.Column(db.String(20), default='pending')
    razorpay_order_id   = db.Column(db.String(100))
    razorpay_payment_id = db.Column(db.String(100))
    razorpay_signature  = db.Column(db.String(255))
    created_at          = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy='joined', cascade='all, delete-orphan')

    def to_dict(self, full=False):
        return {
            'id': self.id, 'order_number': self.order_number, "total": float(self.total),
            'status': self.status, 'payment_status': self.payment_status,
            'items': [i.to_dict() for i in self.items]
        }

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='SET NULL'))
    name       = db.Column(db.String(255), nullable=False)
    price      = db.Column(db.Numeric(10, 2), nullable=False)
    qty        = db.Column(db.Integer, nullable=False, default=1)
    
    def to_dict(self):
        return {'name': self.name, 'price': float(self.price), 'qty': self.qty}

class Coupon(db.Model):
    __tablename__ = 'coupons'
    id           = db.Column(db.Integer, primary_key=True)
    code         = db.Column(db.String(50), unique=True, nullable=False)
    type         = db.Column(db.String(20), default='percentage')
    value        = db.Column(db.Numeric(10, 2), nullable=False)
    min_order    = db.Column(db.Numeric(10, 2), default=0)
''',

    'backend/utils/helpers.py': '''import bcrypt
def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
def success_response(data=None, message="Success", status=200):
    from flask import jsonify
    return jsonify({"success": True, "data": data, "message": message}), status
def error_response(message="Error", status=400):
    from flask import jsonify
    return jsonify({"success": False, "message": message}), status
''',

    'backend/utils/jwt_handler.py': '''import jwt, datetime
from functools import wraps
from flask import request, current_app, jsonify

def generate_token(user_id, role='user'):
    payload = {'user_id': user_id, 'role': role, 'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)}
    return jwt.encode(payload, current_app.config['JWT_SECRET'], algorithm='HS256')

def decode_token(token):
    return jwt.decode(token, current_app.config['JWT_SECRET'], algorithms=['HS256'])

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        if not auth.startswith('Bearer '):
            return jsonify({'error': 'Token missing'}), 401
        try:
            kwargs['current_user'] = decode_token(auth.split(' ')[1])
        except Exception as e:
            return jsonify({'error': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated

def optional_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        kwargs['current_user'] = None
        auth = request.headers.get('Authorization', '')
        if auth.startswith('Bearer '):
            try:
                kwargs['current_user'] = decode_token(auth.split(' ')[1])
            except:
                pass
        return f(*args, **kwargs)
    return decorated
''',

    'backend/controllers/auth_controller.py': '''from flask import request
from models.user import User
from utils.helpers import hash_password, verify_password, success_response, error_response
from utils.jwt_handler import generate_token
from extensions import db

def login():
    data = request.get_json(silent=True) or {}
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()
    if user and verify_password(password, user.password):
        return success_response({"token": generate_token(user.id, user.role), "user": user.to_dict()})
    return error_response('Invalid credentials', 401)

def register():
    data = request.get_json(silent=True) or {}
    pwd = data.get('password')
    if not pwd: return error_response('Password required')
    user = User(name=data.get('name'), email=data.get('email'), password=hash_password(pwd))
    db.session.add(user)
    db.session.commit()
    return success_response({"token": generate_token(user.id), "user": user.to_dict()})
''',

    'backend/controllers/product_controller.py': '''from flask import request
from models.product import Product
from extensions import db
from utils.helpers import success_response, error_response

def get_products():
    products = Product.query.all()
    return success_response([p.to_dict() for p in products])
''',

    'backend/controllers/order_controller.py': '''from flask import request
from models.order import Order
from extensions import db
from utils.helpers import success_response, error_response

def get_my_orders(current_user):
    orders = Order.query.filter_by(user_id=current_user['user_id']).all()
    return success_response([o.to_dict() for o in orders])
''',

    'backend/controllers/payment_controller.py': '''from utils.helpers import success_response
def create_order(current_user):
    return success_response({"order_id": "test_123"})
''',

    'backend/routes/auth_routes.py': '''from flask import Blueprint
from controllers.auth_controller import login, register
auth_bp = Blueprint('auth', __name__)
auth_bp.route('/login', methods=['POST'])(login)
auth_bp.route('/register', methods=['POST'])(register)
''',

    'backend/routes/product_routes.py': '''from flask import Blueprint
from controllers.product_controller import get_products
from utils.jwt_handler import optional_auth
product_bp = Blueprint('products', __name__)
product_bp.route('/', methods=['GET'])(optional_auth(get_products))
''',

    'backend/routes/order_routes.py': '''from flask import Blueprint
from controllers.order_controller import get_my_orders
from utils.jwt_handler import login_required
order_bp = Blueprint('orders', __name__)
order_bp.route('/', methods=['GET'])(login_required(get_my_orders))
''',

    'backend/routes/payment_routes.py': '''from flask import Blueprint
from controllers.payment_controller import create_order
from utils.jwt_handler import login_required
payment_bp = Blueprint('payment', __name__)
payment_bp.route('/create-order', methods=['POST'])(login_required(create_order))
'''
}

for path, content in files.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

print("Files restored!")
