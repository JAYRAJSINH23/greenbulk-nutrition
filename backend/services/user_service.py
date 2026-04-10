from models.product import Wishlist, Product
from extensions import db

class UserService:
    @staticmethod
    def get_wishlist(user_id):
        wishlist_items = Wishlist.query.filter_by(user_id=user_id).all()
        return [db.session.get(Product, item.product_id).to_dict() for item in wishlist_items]

    @staticmethod
    def toggle_wishlist(user_id, product_id):
        item = Wishlist.query.filter_by(user_id=user_id, product_id=product_id).first()
        if item:
            db.session.delete(item)
            db.session.commit()
            return False, "Removed from wishlist"
        else:
            new_item = Wishlist(user_id=user_id, product_id=product_id)
            db.session.add(new_item)
            db.session.commit()
            return True, "Added to wishlist"
