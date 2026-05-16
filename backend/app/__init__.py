from flask import Flask
from flask_cors import CORS

from .bootstrap import bootstrap_real_data, ensure_default_admin
from .config import Config
from .extensions import db, jwt
from .routes.auth import auth_bp
from .routes.calculator import calculator_bp
from .routes.chatbot import chatbot_bp
from .routes.health import health_bp
from .routes.history import history_bp
from .routes.meta import meta_bp
from .routes.programs import programs_bp
from .routes.recommendations import recommendations_bp
from .routes.reviews import reviews_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())
    print("SQLALCHEMY_DATABASE_URI =", app.config.get("SQLALCHEMY_DATABASE_URI"))
    print("AUTO_BOOTSTRAP_DB =", app.config.get("AUTO_BOOTSTRAP_DB"))
    db.init_app(app)
    jwt.init_app(app)

    CORS(
        app,
        resources={r"/api/*": {"origins": [app.config["FRONTEND_URL"], "http://127.0.0.1:5173", "*"]}},
        supports_credentials=False,
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(calculator_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(programs_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(meta_bp)
    app.register_blueprint(health_bp)

    with app.app_context():
        if app.config.get("AUTO_BOOTSTRAP_DB", True):
            bootstrap_real_data(app)
        db.create_all()
        ensure_default_admin()

    return app
