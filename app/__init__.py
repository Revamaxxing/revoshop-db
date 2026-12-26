from flask import Flask

from app.errors import register_error_handlers
from app.extensions import db, migrate
from config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from app import models  # noqa: F401 (registers the models with SQLAlchemy)
    from app.routes.categories import categories_bp
    from app.routes.health import health_bp
    from app.routes.orders import orders_bp
    from app.routes.products import products_bp
    from app.routes.users import users_bp

    app.register_blueprint(categories_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(users_bp)
    register_error_handlers(app)

    return app