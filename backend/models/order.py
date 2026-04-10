from extensions import db
from datetime import datetime

class Order(db.Model):
    __tablename__ = 'orders'
    id                  = db.Column(db.Integer, primary_key=True)
    order_number        = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id             = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), index=True)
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
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id', ondelete='CASCADE'), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='SET NULL'), index=True)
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
