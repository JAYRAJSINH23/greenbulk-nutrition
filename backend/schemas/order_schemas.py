from marshmallow import Schema, fields, validate

class OrderItemSchema(Schema):
    id = fields.Int(required=True)
    name = fields.Str(required=True)
    price = fields.Float(required=True)
    qty = fields.Int(required=True, validate=validate.Range(min=1))

class OrderSchema(Schema):
    ship_name = fields.Str(required=True, validate=validate.Length(min=2))
    ship_phone = fields.Str(required=True, validate=validate.Length(min=10, max=15))
    ship_line1 = fields.Str(required=True)
    ship_city = fields.Str(required=True)
    ship_state = fields.Str(required=True)
    ship_pincode = fields.Str(required=True, validate=validate.Length(min=5, max=10))
    items = fields.List(fields.Nested(OrderItemSchema), required=True, validate=validate.Length(min=1))
    subtotal = fields.Float(required=True)
    discount_amount = fields.Float()
    shipping_charge = fields.Float()
    total = fields.Float(required=True)
    payment_method = fields.Str(validate=validate.OneOf(['cod', 'payment_gateway', 'wallet']))
