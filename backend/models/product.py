from extensions import db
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
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    url        = db.Column(db.String(500), nullable=False)
    alt_text   = db.Column(db.String(255))
    sort_order = db.Column(db.Integer, default=0)
    is_main    = db.Column(db.Boolean, default=False)

class ProductVariant(db.Model):
    __tablename__ = 'product_variants'
    id         = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    name       = db.Column(db.String(100), nullable=False)
    price      = db.Column(db.Numeric(10, 2))
    stock      = db.Column(db.Integer, default=0)

class Review(db.Model):
    __tablename__ = 'reviews'
    id          = db.Column(db.Integer, primary_key=True)
    product_id  = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), index=True)
    rating      = db.Column(db.SmallInteger, nullable=False)
    title       = db.Column(db.String(255))
    body        = db.Column(db.Text)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

class Wishlist(db.Model):
    __tablename__ = 'wishlist'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
