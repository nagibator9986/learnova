from flask import Blueprint

profile_bp = Blueprint("profile", __name__, template_folder="../templates/profile")

from app.profile import routes  # noqa: E402,F401
