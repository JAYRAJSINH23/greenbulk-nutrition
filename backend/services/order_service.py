from models.order import Order, OrderItem
from extensions import db
from datetime import datetime

class OrderService:
    @staticmethod
    def create_order(user_id, order_data):
        order_number = f"GBN{datetime.utcnow().strftime('%y%m%d%H%M%S')}"
        
        order = Order(
            order_number=order_number,
            user_id=user_id,
            ship_name=order_data.get('ship_name'),
            ship_phone=order_data.get('ship_phone'),
            ship_line1=order_data.get('ship_line1'),
            ship_city=order_data.get('ship_city'),
            ship_state=order_data.get('ship_state'),
            ship_pincode=order_data.get('ship_pincode'),
            subtotal=order_data.get('subtotal'),
            discount_amount=order_data.get('discount_amount', 0),
            shipping_charge=order_data.get('shipping_charge', 0),
            total=order_data.get('total'),
            payment_method=order_data.get('payment_method', 'cod'),
            status='pending'
        )
        db.session.add(order)
        
        for i in order_data['items']:
            item = OrderItem(
                name=i.get('name'),
                price=i.get('price'),
                qty=i.get('qty', 1),
                product_id=i.get('id')
            )
            order.items.append(item)
        
        try:
            db.session.commit()
            return order, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_user_orders(user_id):
        return Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()

    @staticmethod
    def get_stats():
        from sqlalchemy import func
        from models.user import User
        from models.product import Product
        
        total_revenue = db.session.query(func.sum(Order.total)).scalar() or 0
        total_orders = Order.query.count()
        total_users = User.query.count()
        total_products = Product.query.count()
        
        return {
            "revenue": float(total_revenue),
            "orders": total_orders,
            "users": total_users,
            "products": total_products
        }
