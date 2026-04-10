# ============================================================
# GreenBulk Nutrition - Flask App Entry Point (app.py)
# ============================================================
from flask import Flask, jsonify
from extensions import db, limiter, cache
from flask_cors import CORS
from config import get_config
from utils.logger import setup_logger
from utils.error_handlers import register_error_handlers

app = Flask(__name__)
app.url_map.strict_slashes = False
app.config.from_object(get_config())

setup_logger(app)
register_error_handlers(app)

db.init_app(app)
limiter.init_app(app)
cache.init_app(app)
cors_origins = app.config['CORS_ORIGINS'] if not app.config['DEBUG'] else "*"
CORS(app, origins=cors_origins, supports_credentials=True)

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
