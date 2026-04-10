from flask_sqlalchemy import SQLAlchemy
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache

db = SQLAlchemy()

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=['200 per day', '80 per hour'],
    storage_uri='memory://',
)

cache = Cache(config={'CACHE_TYPE': 'simple'}) # Using 'simple' (memory) as default, can be switched to 'redis'
