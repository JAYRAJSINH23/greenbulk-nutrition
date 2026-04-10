import razorpay
from flask import current_app
from extensions import db
from models.order import Order
import hmac
import hashlib

class PaymentService:
    @staticmethod
    def _get_client():
        return razorpay.Client(auth=(
            current_app.config['RAZORPAY_KEY_ID'],
            current_app.config['RAZORPAY_KEY_SECRET']
        ))

    @staticmethod
    def create_razorpay_order(amount_in_inr, receipt_id):
        client = PaymentService._get_client()
        data = {
            "amount": int(amount_in_inr * 100), # amount in paise
            "currency": "INR",
            "receipt": str(receipt_id),
        }
        try:
            order = client.order.create(data=data)
            return order, None
        except Exception as e:
            return None, str(e)

    @staticmethod
    def verify_payment(order_id, payment_id, signature):
        client = PaymentService._get_client()
        params_dict = {
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        try:
            client.utility.verify_payment_signature(params_dict)
            return True
        except Exception:
            return False

    @staticmethod
    def update_order_payment(order_number, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        order = Order.query.filter_by(order_number=order_number).first()
        if not order:
            return False
            
        order.razorpay_order_id = razorpay_order_id
        order.razorpay_payment_id = razorpay_payment_id
        order.razorpay_signature = razorpay_signature
        order.payment_status = 'paid'
        order.status = 'confirmed'
        
        db.session.commit()
        return True
