from flask import request
from marshmallow import ValidationError
from schemas.product_schemas import ProductSchema
from services.product_service import ProductService
from utils.helpers import success_response, error_response

def get_products(current_user=None):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    
    filters = {
        'cat': request.args.get('cat'),
        'max_price': request.args.get('max_price'),
        'min_rating': request.args.get('min_rating'),
        'search': request.args.get('search')
    }
    sort_by = request.args.get('sort', 'popular')
    
    pagination = ProductService.list_products(filters, sort_by, page, per_page)
    return success_response({
        'products': [p.to_dict() for p in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page,
        'has_next': pagination.has_next,
        'has_prev': pagination.has_prev
    })

def get_product(slug, current_user=None):
    product = ProductService.get_product_by_slug(slug)
    if not product:
        return error_response('Product not found', 404)
    return success_response(product.to_dict(full=True))

def admin_get_products(current_user=None):
    products = ProductService.admin_list_products()
    return success_response([p.to_dict() for p in products])

def admin_create_product(current_user=None):
    data = request.get_json(silent=True) or {}
    try:
        body = ProductSchema().load(data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    product, error = ProductService.create_product(body)
    if error:
        return error_response(error, 500)
        
    return success_response(product.to_dict(), "Product created successfully", 201)
