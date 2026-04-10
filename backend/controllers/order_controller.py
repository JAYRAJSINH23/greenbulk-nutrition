from flask import request
from marshmallow import ValidationError
from schemas.order_schemas import OrderSchema
from services.order_service import OrderService
from utils.helpers import success_response, error_response

def create_order(current_user):
    data = request.get_json(silent=True) or {}
    try:
        body = OrderSchema().load(data)
    except ValidationError as err:
        return error_response(err.messages, 422)
    
    user_id = current_user['user_id'] if current_user else None
    order, error = OrderService.create_order(user_id, body)
    
    if error:
        return error_response(error, 500)
        
    return success_response({"order_number": order.order_number, "id": order.id}, "Order placed successfully")

def get_my_orders(current_user):
    orders = OrderService.get_user_orders(current_user['user_id'])
    return success_response([o.to_dict() for o in orders])

def get_dashboard_stats():
    stats = OrderService.get_stats()
    return success_response(stats)
