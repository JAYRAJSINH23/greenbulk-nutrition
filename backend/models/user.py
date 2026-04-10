from extensions import db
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

    def set_password(self, password):
        from utils.helpers import hash_password
        self.password = hash_password(password)

    def check_password(self, password):
        from utils.helpers import verify_password
        return verify_password(password, self.password)

    @property
    def is_admin(self):
        return self.role == 'admin'

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'email': self.email,
            'phone': self.phone, 'role': self.role, 'avatar': self.avatar,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
