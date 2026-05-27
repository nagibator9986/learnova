from flask import Flask, render_template
from pathlib import Path
from markupsafe import Markup

from app.config import Config
from app.extensions import db, login_manager, migrate, csrf
from app.utils.helpers import sanitize_html
from app.utils.time import utc_now


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_class)

    Path(app.config["UPLOAD_FOLDER"], "avatars").mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"], "courses").mkdir(parents=True, exist_ok=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    from app.auth import auth_bp
    from app.main import main_bp
    from app.courses import courses_bp
    from app.admin import admin_bp
    from app.instructor import instructor_bp
    from app.profile import profile_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)
    app.register_blueprint(courses_bp, url_prefix="/courses")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(instructor_bp, url_prefix="/instructor")
    app.register_blueprint(profile_bp, url_prefix="/profile")

    @app.errorhandler(404)
    def page_not_found(_):
        return render_template("errors/404.html"), 404

    @app.errorhandler(403)
    def forbidden(_):
        return render_template("errors/403.html"), 403

    @app.errorhandler(500)
    def server_error(_):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.template_filter("safe_html")
    def safe_html_filter(value: str):
        return Markup(sanitize_html(value))

    @app.context_processor
    def inject_globals():
        return {
            "APP_NAME": app.config["APP_NAME"],
            "APP_TAGLINE": app.config["APP_TAGLINE"],
            "current_year": utc_now().year,
        }

    with app.app_context():
        db.create_all()

    return app
