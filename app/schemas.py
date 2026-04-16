from marshmallow import Schema, fields, validate
import uuid


class UserSchemaIn(Schema):
    id = fields.UUID(load_default=uuid.uuid4)
    username = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=10),
    )
    email = fields.Email(required=True)


class DogSchemaIn(Schema):
    id = fields.UUID(load_default=uuid.uuid4)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    age = fields.Int(required=True, validate=validate.Range(min=0, max=30))


class DogSchemaOut(Schema):
    id = fields.UUID()
    name = fields.Str()
    age = fields.Int()


class UserSchemaOut(Schema):
    id = fields.UUID()
    username = fields.Str()
    email = fields.Email()
