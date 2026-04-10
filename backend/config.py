import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'greenbulk-super-secret-key-change-in-production')
    _JWT_SECRET = os.environ.get('JWT_SECRET', 'greenbulk-jwt-secret-change-in-production')
    JWT_SECRET = _JWT_SECRET
    JWT_REFRESH_SECRET = os.environ.get('JWT_REFRESH_SECRET') or _JWT_SECRET
    # Access token: short-lived (minutes). Refresh token: long-lived (days).
    JWT_ACCESS_EXPIRES_MINUTES = int(os.environ.get('JWT_ACCESS_EXPIRES_MINUTES', '15'))
    JWT_REFRESH_EXPIRES_DAYS = int(os.environ.get('JWT_REFRESH_EXPIRES_DAYS', '7'))
    BCRYPT_ROUNDS = int(os.environ.get('BCRYPT_ROUNDS', '12'))
    # Database: Prioritize PostgreSQL/MySQL if DATABASE_URL is set
    # Example DATABASE_URL: mysql+pymysql://user:pass@localhost/dbname or postgresql://user:pass@localhost/dbname
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}")
    if SQLALCHEMY_DATABASE_URI.startswith('postgres://'):
        # Fix for Heroku postgres URLs
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace('postgres://', 'postgresql://', 1)
    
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
