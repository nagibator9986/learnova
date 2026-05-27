from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy import func

from app.admin import admin_bp
from app.admin.forms import CategoryForm, UserAdminForm
from app.extensions import db
from app.models import (
    User,
    UserRole,
    Course,
    Category,
    Enrollment,
    Review,
    Lesson,
)
from app.utils.decorators import admin_required
from app.utils.helpers import slugify, ensure_unique_slug


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(),
        "students": User.query.filter_by(role=UserRole.STUDENT.value).count(),
        "instructors": User.query.filter_by(role=UserRole.INSTRUCTOR.value).count(),
        "courses_total": Course.query.count(),
        "courses_published": Course.query.filter_by(is_published=True).count(),
        "lessons": Lesson.query.count(),
        "enrollments": Enrollment.query.count(),
        "reviews": Review.query.count(),
        "avg_rating": round(
            (db.session.query(func.avg(Review.rating)).scalar() or 0), 2
        ),
    }

    recent_users = User.query.order_by(User.created_at.desc()).limit(6).all()
    recent_courses = Course.query.order_by(Course.created_at.desc()).limit(6).all()
    top_courses = (
        db.session.query(Course, func.count(Enrollment.id).label("e"))
        .outerjoin(Enrollment, Enrollment.course_id == Course.id)
        .group_by(Course.id)
        .order_by(func.count(Enrollment.id).desc())
        .limit(5)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_users=recent_users,
        recent_courses=recent_courses,
        top_courses=top_courses,
    )


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    page = request.args.get("page", 1, type=int)
    role = request.args.get("role", "", type=str)
    q = request.args.get("q", "", type=str).strip()

    query = User.query
    if role and role in {r.value for r in UserRole}:
        query = query.filter(User.role == role)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (User.full_name.ilike(like)) | (User.email.ilike(like))
        )

    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    return render_template(
        "admin/users.html",
        pagination=pagination,
        users=pagination.items,
        roles=UserRole.choices(),
        active_role=role,
        q=q,
    )


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserAdminForm(obj=user)

    if form.validate_on_submit():
        new_email = form.email.data.lower().strip()
        if (
            new_email != user.email
            and User.query.filter_by(email=new_email).first() is not None
        ):
            flash("Email уже занят другим пользователем.", "error")
        else:
            user.email = new_email
            user.full_name = form.full_name.data.strip()
            user.role = form.role.data
            user.is_active = form.is_active.data
            db.session.commit()
            flash("Пользователь обновлён.", "success")
            return redirect(url_for("admin.users"))

    return render_template("admin/user_form.html", form=form, user=user)


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Нельзя удалить самого себя.", "error")
        return redirect(url_for("admin.users"))
    db.session.delete(user)
    db.session.commit()
    flash("Пользователь удалён.", "info")
    return redirect(url_for("admin.users"))


@admin_bp.route("/courses")
@login_required
@admin_required
def courses():
    page = request.args.get("page", 1, type=int)
    pagination = Course.query.order_by(Course.created_at.desc()).paginate(
        page=page, per_page=15, error_out=False
    )
    return render_template(
        "admin/courses.html", pagination=pagination, courses=pagination.items
    )


@admin_bp.route("/courses/<int:course_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_course(course_id):
    course = Course.query.get_or_404(course_id)
    course.is_published = not course.is_published
    db.session.commit()
    flash(
        f"Курс {'опубликован' if course.is_published else 'снят с публикации'}.",
        "success",
    )
    return redirect(url_for("admin.courses"))


@admin_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash("Курс удалён.", "info")
    return redirect(url_for("admin.courses"))


@admin_bp.route("/categories", methods=["GET", "POST"])
@login_required
@admin_required
def categories():
    form = CategoryForm()
    if form.validate_on_submit():
        slug = ensure_unique_slug(Category, slugify(form.name.data))
        db.session.add(
            Category(
                name=form.name.data.strip(),
                slug=slug,
                icon=form.icon.data or "📚",
                description=form.description.data or "",
            )
        )
        db.session.commit()
        flash("Категория создана.", "success")
        return redirect(url_for("admin.categories"))

    all_categories = Category.query.order_by(Category.name).all()
    return render_template(
        "admin/categories.html", form=form, categories=all_categories
    )


@admin_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_category(category_id):
    cat = Category.query.get_or_404(category_id)
    db.session.delete(cat)
    db.session.commit()
    flash("Категория удалена.", "info")
    return redirect(url_for("admin.categories"))
