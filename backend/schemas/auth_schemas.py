from marshmallow import Schema, fields, validate


class LoginSchema(Schema):
    email = fields.Email(required=True)
    password = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=256),
    )


class RegisterSchema(Schema):
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100),
    )
    email = fields.Email(required=True)
    phone = fields.Str(
        required=False,
        load_default=None,
        allow_none=True,
        validate=validate.Length(max=20),
    )
    password = fields.Str(
        required=True,
        validate=validate.Length(min=8, max=128),
    )


class RefreshSchema(Schema):
    refresh_token = fields.Str(
        required=True,
        validate=validate.Length(min=10, max=4096),
    )
