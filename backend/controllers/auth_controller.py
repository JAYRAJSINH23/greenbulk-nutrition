from flask import request
from marshmallow import ValidationError
from schemas.auth_schemas import LoginSchema, RegisterSchema, RefreshSchema
from services.auth_service import AuthService
from utils.helpers import success_response, error_response

def login():
    data = request.get_json(silent=True) or {}
    try:
        body = LoginSchema().load(data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    data, error = AuthService.login_user(body['email'], body['password'])
    if error:
        return error_response(error, 401)
    
    return success_response(data)

def register():
    data = request.get_json(silent=True) or {}
    try:
        body = RegisterSchema().load(data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    data, error = AuthService.register_user(
        name=body['name'],
        email=body['email'],
        password=body['password'],
        phone=body.get('phone')
    )
    if error:
        return error_response(error, 400 if "registered" in error else 500)
    
    return success_response(data, message="Registered", status=201)

def refresh():
    data = request.get_json(silent=True) or {}
    try:
        body = RefreshSchema().load(data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    data, error = AuthService.refresh_token(body['refresh_token'])
    if error:
        return error_response(error, 401)
    
    return success_response(data)
