from app import app
from extensions import db
from models.user import User
from models.product import Product
from models.order import Order, OrderItem, Coupon
from utils.helpers import hash_password
from datetime import datetime

def seed_database():
    with app.app_context():
        # Clear existing
        db.drop_all()
        db.create_all()

        print("Seeding database...")
        
        # ─── Super Admin ──────────────────────────────────────────────
        admin = User(
            name='Super Admin',
            email='admin@greenbulk.in',
            phone='+91 99999 99999',
            role='admin'
        )
        admin.set_password('Admin@123')
        db.session.add(admin)

        # ─── Coupons ──────────────────────────────────────────────────
        coupons = [
            Coupon(code='GREEN20', type='percentage', value=20, min_order=999),
            Coupon(code='BULK15', type='percentage', value=15, min_order=2000),
            Coupon(code='MEMBER15', type='percentage', value=15, min_order=500),
        ]
        db.session.add_all(coupons)

        # ─── Products ─────────────────────────────────────────────────
        products = [
            # Whey Protein
            Product(name='Premium Whey Protein Isolate – Chocolate', slug='whey-isolate-choc', category_slug='whey', price=3999, original_price=4999, stock=50, status='published', is_featured=True, badge='Best Seller', rating=4.8, review_count=1240, main_image='https://images.unsplash.com/photo-1593095948071-474c5cc2989d?w=800&q=80', description="Our ultra-filtered whey isolate provides 25g of high-quality protein per serving with zero sugar and less than 1g of fat."),
            Product(name='Whey Protein – Vanilla Cream', slug='whey-vanilla', category_slug='whey', price=2499, original_price=3299, stock=30, status='published', rating=4.6, review_count=850, main_image='https://images.unsplash.com/photo-1579722821273-0f6c1d44362f?w=800&q=80', description="Delicious and creamy vanilla whey protein concentrate, ideal for post-workout recovery."),
            
            # Mass Gainer
            Product(name='Advanced Mass Gainer XXL', slug='mass-gainer-xxl', category_slug='mass', price=2999, original_price=4299, stock=20, status='published', is_featured=True, badge='New', rating=4.5, review_count=420, main_image='https://images.unsplash.com/photo-1526506118085-60ce8714f8c5?w=800&q=80', description="Fuel your gains with 1200+ calories and 50g of protein per serving. Perfect for hard gainers."),
            
            # Creatine
            Product(name='Micronized Creatine Monohydrate', slug='creatine-mono', category_slug='creatine', price=999, original_price=1299, stock=100, status='published', badge='Sale', rating=4.9, review_count=2100, main_image='https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=800&q=80', description="Enhance your strength and performance with our pure micronized creatine monohydrate."),
            
            # Pre-Workout
            Product(name='Extreme Focus Pre-Workout – Blue Razz', slug='pre-workout-blue', category_slug='preworkout', price=1499, original_price=1999, stock=45, status='published', rating=4.7, review_count=680, main_image='https://images.unsplash.com/photo-1544717305-2782549b5136?w=800&q=80', description="Boost your energy and focus with our signature pre-workout formula."),
            
            # BCAA
            Product(name='BCAA 2:1:1 Recover – Watermelon', slug='bcaa-recover', category_slug='bcaa', price=1299, original_price=1699, stock=60, status='published', rating=4.4, review_count=350, main_image='https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?w=800&q=80', description="Optimize muscle recovery and hydrate with essential branched-chain amino acids.")
        ]
        db.session.add_all(products)
        db.session.commit()

        # ─── Mock Orders ──────────────────────────────────────────────
        for i in range(5):
            order = Order(
                order_number=f"GBN000{i+1}", ship_name=f"User {i}", ship_phone="9999999999", 
                ship_line1="Area 51", ship_city="Mumbai", ship_state="Maharashtra", ship_pincode="400001",
                subtotal=2499, total=2499 + 99, shipping_charge=99, payment_method='cod', status='delivered' if i < 3 else 'pending'
            )
            db.session.add(order)
        
        db.session.commit()
        print("Database seeding completed.")

if __name__ == '__main__':
    seed_database()
