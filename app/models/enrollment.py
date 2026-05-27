from app.extensions import db
from app.utils.time import utc_now


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    __table_args__ = (
        db.UniqueConstraint("user_id", "course_id", name="uq_enrollment_user_course"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship("User", back_populates="enrollments")
    course = db.relationship("Course", back_populates="enrollments")
    lesson_progress = db.relationship(
        "LessonProgress", back_populates="enrollment", cascade="all, delete-orphan"
    )

    @property
    def completed_lesson_ids(self) -> set[int]:
        return {p.lesson_id for p in self.lesson_progress if p.completed_at is not None}

    @property
    def progress_percent(self) -> int:
        total = self.course.lesson_count
        if total == 0:
            return 0
        done = len(self.completed_lesson_ids)
        return int(round(done * 100 / total))

    @property
    def is_completed(self) -> bool:
        return self.completed_at is not None or (
            self.course.lesson_count > 0 and self.progress_percent == 100
        )


class LessonProgress(db.Model):
    __tablename__ = "lesson_progress"
    __table_args__ = (
        db.UniqueConstraint(
            "enrollment_id", "lesson_id", name="uq_progress_enrollment_lesson"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(
        db.Integer, db.ForeignKey("enrollments.id"), nullable=False
    )
    lesson_id = db.Column(db.Integer, db.ForeignKey("lessons.id"), nullable=False)
    completed_at = db.Column(db.DateTime, default=utc_now, nullable=False)

    enrollment = db.relationship("Enrollment", back_populates="lesson_progress")
    lesson = db.relationship("Lesson", back_populates="progress_records")
