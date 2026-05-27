from flask import render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user

from app.extensions import db
from app.instructor import instructor_bp
from app.instructor.forms import CourseForm, LessonForm
from app.models import Course, Lesson, Enrollment
from app.utils.decorators import instructor_required
from app.utils.helpers import (
    ensure_unique_slug,
    sanitize_html,
    save_uploaded_image,
    slugify,
)


def _owned_course_or_404(course_id: int) -> Course:
    course = Course.query.get_or_404(course_id)
    if not (current_user.is_admin or course.instructor_id == current_user.id):
        abort(403)
    return course


@instructor_bp.route("/")
@login_required
@instructor_required
def dashboard():
    if current_user.is_admin:
        courses = Course.query.order_by(Course.created_at.desc()).all()
    else:
        courses = (
            Course.query.filter_by(instructor_id=current_user.id)
            .order_by(Course.created_at.desc())
            .all()
        )
    total_students = sum(c.student_count for c in courses)
    published = sum(1 for c in courses if c.is_published)
    return render_template(
        "instructor/dashboard.html",
        courses=courses,
        total_students=total_students,
        published=published,
    )


@instructor_bp.route("/courses/new", methods=["GET", "POST"])
@login_required
@instructor_required
def create_course():
    form = CourseForm()
    if form.validate_on_submit():
        category_id = form.category_id.data if form.category_id.data else None
        slug = ensure_unique_slug(Course, slugify(form.title.data))
        course = Course(
            title=form.title.data.strip(),
            slug=slug,
            short_description=form.short_description.data.strip(),
            description=sanitize_html(form.description.data),
            level=form.level.data,
            price=form.price.data or 0,
            language=form.language.data or "Русский",
            is_published=form.is_published.data,
            instructor_id=current_user.id,
            category_id=category_id,
        )
        if form.cover.data:
            path = save_uploaded_image(form.cover.data, "courses")
            if path:
                course.cover_image = path
        db.session.add(course)
        db.session.commit()
        flash("Курс создан.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template(
        "instructor/course_form.html", form=form, course=None, title="Новый курс"
    )


@instructor_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
@instructor_required
def edit_course(course_id):
    course = _owned_course_or_404(course_id)
    form = CourseForm(obj=course)
    if not form.is_submitted() and course.category_id is None:
        form.category_id.data = 0

    if form.validate_on_submit():
        new_title = form.title.data.strip()
        new_slug_base = slugify(new_title)
        category_id = form.category_id.data if form.category_id.data else None

        if new_slug_base and new_slug_base != slugify(course.title):
            course.slug = ensure_unique_slug(
                Course, new_slug_base, exclude_id=course.id
            )

        course.title = new_title
        course.short_description = form.short_description.data.strip()
        course.description = sanitize_html(form.description.data)
        course.level = form.level.data
        course.price = form.price.data or 0
        course.language = form.language.data or "Русский"
        course.is_published = form.is_published.data
        course.category_id = category_id

        if form.cover.data:
            path = save_uploaded_image(form.cover.data, "courses")
            if path:
                course.cover_image = path
        db.session.commit()
        flash("Курс обновлён.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template(
        "instructor/course_form.html",
        form=form,
        course=course,
        title=f"Редактировать: {course.title}",
    )


@instructor_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@login_required
@instructor_required
def delete_course(course_id):
    course = _owned_course_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash("Курс удалён.", "info")
    return redirect(url_for("instructor.dashboard"))


@instructor_bp.route("/courses/<int:course_id>/lessons/new", methods=["GET", "POST"])
@login_required
@instructor_required
def create_lesson(course_id):
    course = _owned_course_or_404(course_id)
    form = LessonForm()
    if not form.order.data:
        form.order.data = (course.lesson_count + 1)

    if form.validate_on_submit():
        lesson = Lesson(
            course_id=course.id,
            title=form.title.data.strip(),
            description=form.description.data or "",
            content=sanitize_html(form.content.data),
            video_url=form.video_url.data or "",
            duration_minutes=form.duration_minutes.data or 0,
            order=form.order.data or (course.lesson_count + 1),
            is_free_preview=form.is_free_preview.data,
        )
        db.session.add(lesson)
        db.session.commit()
        flash("Урок добавлен.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template(
        "instructor/lesson_form.html",
        form=form,
        course=course,
        lesson=None,
        title="Новый урок",
    )


@instructor_bp.route(
    "/courses/<int:course_id>/lessons/<int:lesson_id>/edit", methods=["GET", "POST"]
)
@login_required
@instructor_required
def edit_lesson(course_id, lesson_id):
    course = _owned_course_or_404(course_id)
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    form = LessonForm(obj=lesson)

    if form.validate_on_submit():
        lesson.title = form.title.data.strip()
        lesson.description = form.description.data or ""
        lesson.content = sanitize_html(form.content.data)
        lesson.video_url = form.video_url.data or ""
        lesson.duration_minutes = form.duration_minutes.data or 0
        lesson.order = form.order.data or lesson.order
        lesson.is_free_preview = form.is_free_preview.data
        db.session.commit()
        flash("Урок обновлён.", "success")
        return redirect(url_for("instructor.edit_course", course_id=course.id))

    return render_template(
        "instructor/lesson_form.html",
        form=form,
        course=course,
        lesson=lesson,
        title=f"Редактировать урок: {lesson.title}",
    )


@instructor_bp.route(
    "/courses/<int:course_id>/lessons/<int:lesson_id>/delete", methods=["POST"]
)
@login_required
@instructor_required
def delete_lesson(course_id, lesson_id):
    course = _owned_course_or_404(course_id)
    lesson = Lesson.query.filter_by(id=lesson_id, course_id=course.id).first_or_404()
    db.session.delete(lesson)
    db.session.commit()
    flash("Урок удалён.", "info")
    return redirect(url_for("instructor.edit_course", course_id=course.id))
