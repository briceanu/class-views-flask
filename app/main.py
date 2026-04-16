from flask import Flask
from app.extensions import db
from flask_cors import CORS
from app.db_connection import DB_URL
from flask_migrate import Migrate
from app.views import ItemAPI, GroupAPI
from app.models import User, Dog

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = DB_URL


db.init_app(app)
CORS(app, resources={r"/*": {"origins": "*"}})

migrate = Migrate(app, db)


def register_api(app, model, name):
    item = ItemAPI.as_view(f"{name}-item", model)
    group = GroupAPI.as_view(f"{name}-group", model)
    app.add_url_rule(f"/{name}/<int:id>", view_func=item)
    app.add_url_rule(f"/{name}/", view_func=group)


register_api(app, User, "users")
register_api(app, Dog, "dogs")

if __name__ == "__main__":
    app.run(debug=True)
