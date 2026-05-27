from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.extensions import db
from app.models import Enrollment
from app.profile import profile_bp
from app.profile.forms import ProfileForm, PasswordForm
from app.utils.helpers import save_uploaded_image


@profile_bp.route("/")
@login_required
def dashboard():
    enrollments = (
        Enrollment.query.filter_by(user_id=current_user.id)
        .order_by(Enrollment.enrolled_at.desc())
        .all()
    )
    in_progress = [e for e in enrollments if not e.is_completed]
    completed = [e for e in enrollments if e.is_completed]
    return render_template(
        "profile/dashboard.html",
        enrollments=enrollments,
        in_progress=in_progress,
        completed=completed,
    )


@profile_bp.route("/courses")
@login_required
def my_courses():
    enrollments = (
        Enrollment.query.filter_by(user_id=current_user.id)
        .order_by(Enrollment.enrolled_at.desc())
        .all()
    )
    return render_template("profile/my_courses.html", enrollments=enrollments)


@profile_bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    form = ProfileForm(obj=current_user)
    password_form = PasswordForm()

    if request.method == "POST" and form.submit.data and form.validate_on_submit():
        current_user.full_name = form.full_name.data.strip()
        current_user.bio = form.bio.data or ""
        if form.avatar.data:
            path = save_uploaded_image(form.avatar.data, "avatars")
            if path:
                current_user.avatar = path
        db.session.commit()
        flash("Профиль обновлён.", "success")
        return redirect(url_for("profile.settings"))

    return render_template(
        "profile/settings.html", form=form, password_form=password_form
    )


@profile_bp.route("/settings/password", methods=["POST"])
@login_required
def change_password():
    form = PasswordForm()
    profile_form = ProfileForm(obj=current_user)
    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Неверный текущий пароль.", "error")
            return redirect(url_for("profile.settings"))
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash("Пароль успешно изменён.", "success")
        return redirect(url_for("profile.settings"))

    return render_template(
        "profile/settings.html", form=profile_form, password_form=form
    )
