from flask import render_template
from sqlalchemy import func

from app.extensions import db
from app.main import main_bp
from app.models import Course, Category, User, Enrollment, UserRole


@main_bp.route("/")
def index():
    featured = (
        Course.query.filter_by(is_published=True)
        .order_by(Course.created_at.desc())
        .limit(6)
        .all()
    )
    categories = Category.query.order_by(Category.name).limit(8).all()

    stats = {
        "courses": Course.query.filter_by(is_published=True).count(),
        "students": User.query.filter_by(role=UserRole.STUDENT.value).count(),
        "instructors": User.query.filter_by(role=UserRole.INSTRUCTOR.value).count(),
        "enrollments": Enrollment.query.count(),
    }

    top_instructors = (
        db.session.query(User, func.count(Course.id).label("c"))
        .join(Course, Course.instructor_id == User.id)
        .filter(User.role == UserRole.INSTRUCTOR.value, Course.is_published == True)  # noqa: E712
        .group_by(User.id)
        .order_by(func.count(Course.id).desc())
        .limit(4)
        .all()
    )

    return render_template(
        "main/index.html",
        featured=featured,
        categories=categories,
        stats=stats,
        top_instructors=top_instructors,
    )


@main_bp.route("/about")
def about():
    return render_template("main/about.html")
