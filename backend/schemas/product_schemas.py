from marshmallow import Schema, fields, validate

class ProductSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    slug = fields.Str(required=True, validate=validate.Length(min=2, max=100))
    price = fields.Float(required=True, validate=validate.Range(min=0))
    original_price = fields.Float(validate=validate.Range(min=0))
    category_slug = fields.Str(required=True)
    stock = fields.Int(validate=validate.Range(min=0))
    description = fields.Str()
    status = fields.Str(validate=validate.OneOf(['draft', 'published', 'archived']))
    image_url = fields.Str()
    rating = fields.Float()
    review_count = fields.Int()
