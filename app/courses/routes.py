from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy import or_

from app.courses import courses_bp
from app.courses.forms import ReviewForm
from app.extensions import db
from app.models import (
    Course,
    Category,
    Lesson,
    Enrollment,
    LessonProgress,
    Review,
    CourseLevel,
)
from app.utils.time import utc_now


@courses_bp.route("/")
def catalog():
    q = request.args.get("q", "", type=str).strip()
    category_slug = request.args.get("category", "", type=str)
    level = request.args.get("level", "", type=str)
    sort = request.args.get("sort", "newest", type=str)
    page = request.args.get("page", 1, type=int)

    query = Course.query.filter_by(is_published=True)

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Course.title.ilike(like), Course.short_description.ilike(like))
        )
    if category_slug:
        cat = Category.query.filter_by(slug=category_slug).first()
        if cat:
            query = query.filter(Course.category_id == cat.id)
    if level and level in {c.value for c in CourseLevel}:
        query = query.filter(Course.level == level)

    if sort == "price_low":
        query = query.order_by(Course.price.asc())
    elif sort == "price_high":
        query = query.order_by(Course.price.desc())
    elif sort == "title":
        query = query.order_by(Course.title.asc())
    else:
        query = query.order_by(Course.created_at.desc())

    pagination = query.paginate(page=page, per_page=9, error_out=False)
    categories = Category.query.order_by(Category.name).all()

    return render_template(
        "courses/catalog.html",
        pagination=pagination,
        courses=pagination.items,
        categories=categories,
        levels=CourseLevel.choices(),
        q=q,
        active_category=category_slug,
        active_level=level,
        active_sort=sort,
    )


@courses_bp.route("/<slug>")
def detail(slug):
    course = Course.query.filter_by(slug=slug).first_or_404()
    if not course.is_published and not (
        current_user.is_authenticated
        and (current_user.is_admin or current_user.id == course.instructor_id)
    ):
        abort(404)

    enrollment = None
    has_reviewed = False
    if current_user.is_authenticated:
        enrollment = Enrollment.query.filter_by(
            user_id=current_user.id, course_id=course.id
        ).first()
        has_reviewed = (
            Review.query.filter_by(
                user_id=current_user.id, course_id=course.id
            ).first()
            is not None
        )

    review_form = ReviewForm()
    reviews = (
        Review.query.filter_by(course_id=course.id)
        .order_by(Review.created_at.desc())
        .all()
    )

    return render_template(
        "courses/detail.html",
        course=course,
        enrollment=enrollment,
        has_reviewed=has_reviewed,
        review_form=review_form,
        reviews=reviews,
    )


@courses_bp.route("/<slug>/enroll", methods=["POST"])
@login_required
def enroll(slug):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()

    if current_user.id == course.instructor_id:
        flash("Вы не можете записаться на свой собственный курс.", "error")
        return redirect(url_for("courses.detail", slug=slug))

    existing = Enrollment.query.filter_by(
        user_id=current_user.id, course_id=course.id
    ).first()
    if existing:
        flash("Вы уже записаны на этот курс.", "info")
        return redirect(url_for("courses.detail", slug=slug))

    db.session.add(Enrollment(user_id=current_user.id, course_id=course.id))
    db.session.commit()
    flash(f"Вы записаны на «{course.title}». Удачного обучения!", "success")
    return redirect(url_for("courses.learn", slug=slug))


@courses_bp.route("/<slug>/learn")
@courses_bp.route("/<slug>/learn/<int:lesson_id>")
@login_required
def learn(slug, lesson_id: int | None = None):
    course = Course.query.filter_by(slug=slug).first_or_404()
    enrollment = Enrollment.query.filter_by(
        user_id=current_user.id, course_id=course.id
    ).first()

    can_admin = current_user.is_admin or current_user.id == course.instructor_id
    if not enrollment and not can_admin:
        flash("Сначала запишитесь на курс.", "info")
        return redirect(url_for("courses.detail", slug=slug))

    if not course.lessons:
        flash("В курсе пока нет уроков.", "info")
        return redirect(url_for("courses.detail", slug=slug))

    if lesson_id is None:
        current_lesson = course.lessons[0]
    else:
        current_lesson = next((l for l in course.lessons if l.id == lesson_id), None)
        if current_lesson is None:
            abort(404)

    completed_ids = enrollment.completed_lesson_ids if enrollment else set()

    return render_template(
        "courses/learn.html",
        course=course,
        enrollment=enrollment,
        current_lesson=current_lesson,
        completed_ids=completed_ids,
    )


@courses_bp.route("/<slug>/lesson/<int:lesson_id>/complete", methods=["POST"])
@login_required
def complete_lesson(slug, lesson_id):
    course = Course.query.filter_by(slug=slug).first_or_404()
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    enrollment = Enrollment.query.filter_by(
        user_id=current_user.id, course_id=course.id
    ).first_or_404()

    existing = LessonProgress.query.filter_by(
        enrollment_id=enrollment.id, lesson_id=lesson.id
    ).first()
    if not existing:
        db.session.add(
            LessonProgress(enrollment_id=enrollment.id, lesson_id=lesson.id)
        )

    db.session.flush()
    if enrollment.progress_percent == 100 and enrollment.completed_at is None:
        enrollment.completed_at = utc_now()
        flash("Поздравляем! Курс пройден полностью.", "success")
    else:
        flash("Урок отмечен как пройденный.", "success")
    db.session.commit()

    next_lesson = next(
        (l for l in course.lessons if l.order > lesson.order), None
    )
    target = next_lesson.id if next_lesson else lesson.id
    return redirect(url_for("courses.learn", slug=slug, lesson_id=target))


@courses_bp.route("/<slug>/review", methods=["POST"])
@login_required
def add_review(slug):
    course = Course.query.filter_by(slug=slug, is_published=True).first_or_404()
    enrollment = Enrollment.query.filter_by(
        user_id=current_user.id, course_id=course.id
    ).first()
    if not enrollment:
        flash("Чтобы оставить отзыв, запишитесь на курс.", "error")
        return redirect(url_for("courses.detail", slug=slug))

    if Review.query.filter_by(
        user_id=current_user.id, course_id=course.id
    ).first():
        flash("Вы уже оставляли отзыв на этот курс.", "info")
        return redirect(url_for("courses.detail", slug=slug))

    form = ReviewForm()
    if form.validate_on_submit():
        db.session.add(
            Review(
                user_id=current_user.id,
                course_id=course.id,
                rating=form.rating.data,
                comment=form.comment.data or "",
            )
        )
        db.session.commit()
        flash("Спасибо за отзыв!", "success")
    else:
        flash("Не удалось сохранить отзыв. Проверьте оценку.", "error")
    return redirect(url_for("courses.detail", slug=slug))
