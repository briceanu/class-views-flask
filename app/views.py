from flask.views import MethodView
from flask import jsonify, request
from app.extensions import db
from app.models import User, Dog
from app.schemas import UserSchemaIn, DogSchemaIn, UserSchemaOut, DogSchemaOut
from sqlalchemy.exc import IntegrityError

SCHEMA_MAP = {
    User: UserSchemaIn(),
    Dog: DogSchemaIn(),
}

SCHEMA_MAP_OUT = {
    User: UserSchemaOut(),
    Dog: DogSchemaOut(),
}


class ItemAPI(MethodView):
    init_every_request = False

    def __init__(self, model):
        self.model = model
        self.schema = SCHEMA_MAP[model]

    def _get_item(self, id):
        return self.model.query.get_or_404(id)

    def get(self, id):
        item = self._get_item(id)
        return jsonify(item.to_json())

    def patch(self, id):
        item = self._get_item(id)
        errors = self.schema.validate(request.json)

        if errors:
            return jsonify(errors), 400

        item.update_from_json(request.json)
        db.session.commit()
        return jsonify(item.to_json())

    def delete(self, id):
        item = self._get_item(id)
        db.session.delete(item)
        db.session.commit()
        return "", 204


class GroupAPI(MethodView):
    init_every_request = False

    def __init__(self, model):
        self.model = model
        self.schema = SCHEMA_MAP[model]
        self.schema_out = SCHEMA_MAP_OUT[model]

    def get(self):
        items = self.model.query.all()
        return jsonify([self.schema_out.dump(item) for item in items])

    def post(self):
        try:
            errors = self.schema.validate(request.json)
            if errors:
                return jsonify(errors), 400
            data = self.schema.load(request.json)
            item = self.model(**data)

            db.session.add(item)
            db.session.commit()
            return jsonify(self.schema.dump(item))
        except IntegrityError as e:
            db.session.rollback()

            error_str = str(e.orig)

            if "users_email_key" in error_str:
                return jsonify(
                    {
                        "error": "Validation error",
                        "fields": {
                            "email": f"{request.json.get('email')} email is already registered"
                        },
                    }
                ), 409
            if "dogs_name_key" in error_str:
                return jsonify(
                    {
                        "error": "Validation error",
                        "fields": {
                            "name": f"{request.json.get('name')} name is already taken"
                        },
                    }
                ), 409

            if "users_username_key" in error_str:
                return jsonify(
                    {
                        "error": "Validation error",
                        "fields": {
                            "username": f"{request.json.get('username')} name is already taken"
                        },
                    }
                ), 409

            return jsonify({"error": "Database error"}), 500
