from models.product import Product
from extensions import db
from sqlalchemy import or_

class ProductService:
    @staticmethod
    def list_products(filters, sort_by='popular', page=1, per_page=12):
        query = Product.query.filter_by(status='published')
        
        cat = filters.get('cat')
        max_price = filters.get('max_price')
        min_rating = filters.get('min_rating')
        search = filters.get('search')
        
        if cat and cat != 'all':
            query = query.filter(Product.category_slug == cat)
        if max_price:
            query = query.filter(Product.price <= float(max_price))
        if min_rating:
            query = query.filter(Product.rating >= float(min_rating))
        if search:
            query = query.filter(or_(Product.name.contains(search), Product.description.contains(search)))
            
        # Sorting
        if sort_by == 'price-asc':
            query = query.order_by(Product.price.asc())
        elif sort_by == 'price-desc':
            query = query.order_by(Product.price.desc())
        elif sort_by == 'rating':
            query = query.order_by(Product.rating.desc())
        elif sort_by == 'newest':
            query = query.order_by(Product.created_at.desc())
            
        return query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_product_by_slug(slug):
        return Product.query.filter_by(slug=slug, status='published').first()

    @staticmethod
    def admin_list_products():
        return Product.query.all()

    @staticmethod
    def create_product(data):
        product = Product(
            name=data.get('name'),
            slug=data.get('slug'),
            price=data.get('price'),
            original_price=data.get('original_price'),
            category_slug=data.get('category_slug'),
            stock=data.get('stock', 0),
            description=data.get('description'),
            status=data.get('status', 'draft')
        )
        db.session.add(product)
        try:
            db.session.commit()
            return product, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
