from flask import request
from extensions import db
from services.payment_service import PaymentService
from services.order_service import OrderService
from utils.helpers import success_response, error_response
from models.order import Order

def create_order(current_user):
    data = request.get_json(silent=True) or {}
    order_id = data.get('order_id')
    
    order = db.session.get(Order, order_id) if order_id else None
    if not order:
        return error_response('Order not found', 404)
        
    rp_order, error = PaymentService.create_razorpay_order(float(order.total), order.order_number)
    if error:
        return error_response(error, 500)
        
    return success_response(rp_order)

def verify_payment(current_user):
    data = request.get_json(silent=True) or {}
    razorpay_order_id = data.get('razorpay_order_id')
    razorpay_payment_id = data.get('razorpay_payment_id')
    razorpay_signature = data.get('razorpay_signature')
    order_number = data.get('order_number')
    
    is_valid = PaymentService.verify_payment(razorpay_order_id, razorpay_payment_id, razorpay_signature)
    if not is_valid:
        return error_response('Invalid payment signature', 400)
        
    success = PaymentService.update_order_payment(order_number, razorpay_order_id, razorpay_payment_id, razorpay_signature)
    if not success:
        return error_response('Order update failed', 500)
        
    return success_response(None, "Payment verified successfully")
