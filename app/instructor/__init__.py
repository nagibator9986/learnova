from flask import Blueprint

instructor_bp = Blueprint(
    "instructor", __name__, template_folder="../templates/instructor"
)

from app.instructor import routes  # noqa: E402,F401
