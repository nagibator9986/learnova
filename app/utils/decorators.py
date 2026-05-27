from functools import wraps

from flask import abort
from flask_login import current_user

from app.models import UserRole


def role_required(*roles: str):
    """Restrict route to users whose role is in `roles`."""

    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapper

    return decorator


admin_required = role_required(UserRole.ADMIN.value)
instructor_required = role_required(UserRole.INSTRUCTOR.value, UserRole.ADMIN.value)
