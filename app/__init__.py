from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# We create db and migrate here so every other file can import them.
db = SQLAlchemy()
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    # A simple SQLite database file is enough for this project.
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///workout.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    migrate.init_app(app, db)

    # Import the models so Flask-Migrate can see the tables.
    from app import models  # noqa: F401

    # Add all the routes to this app.
    from app.routes import register_routes
    register_routes(app)

    return app