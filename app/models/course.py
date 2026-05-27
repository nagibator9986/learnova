from enum import Enum

from sqlalchemy import func

from app.extensions import db
from app.utils.time import utc_now


class CourseLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

    @classmethod
    def choices(cls):
        labels = {"beginner": "Начальный", "intermediate": "Средний", "advanced": "Продвинутый"}
        return [(c.value, labels[c.value]) for c in cls]


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    slug = db.Column(db.String(180), unique=True, nullable=False, index=True)
    short_description = db.Column(db.String(280), nullable=False)
    description = db.Column(db.Text, nullable=False)
    cover_image = db.Column(db.String(255), default="")
    price = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    level = db.Column(db.String(20), default=CourseLevel.BEGINNER.value, nullable=False)
    language = db.Column(db.String(20), default="Русский")
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=utc_now, onupdate=utc_now, nullable=False
    )

    instructor_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)

    instructor = db.relationship("User", back_populates="courses_taught")
    category = db.relationship("Category", back_populates="courses")
    lessons = db.relationship(
        "Lesson",
        back_populates="course",
        cascade="all, delete-orphan",
        order_by="Lesson.order",
    )
    enrollments = db.relationship(
        "Enrollment", back_populates="course", cascade="all, delete-orphan"
    )
    reviews = db.relationship(
        "Review", back_populates="course", cascade="all, delete-orphan"
    )

    @property
    def lesson_count(self) -> int:
        return len(self.lessons)

    @property
    def total_duration_minutes(self) -> int:
        return sum((l.duration_minutes or 0) for l in self.lessons)

    @property
    def total_duration_human(self) -> str:
        m = self.total_duration_minutes
        if m < 60:
            return f"{m} мин"
        hours = m // 60
        mins = m % 60
        return f"{hours} ч {mins} мин" if mins else f"{hours} ч"

    @property
    def student_count(self) -> int:
        return len(self.enrollments)

    @property
    def average_rating(self) -> float:
        if not self.reviews:
            return 0.0
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)

    @property
    def review_count(self) -> int:
        return len(self.reviews)

    @property
    def level_label(self) -> str:
        return dict(CourseLevel.choices()).get(self.level, self.level)

    @property
    def is_free(self) -> bool:
        return float(self.price or 0) == 0

    def __repr__(self) -> str:
        return f"<Course {self.title}>"
