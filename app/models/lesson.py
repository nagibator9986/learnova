from app.extensions import db


class Lesson(db.Model):
    __tablename__ = "lessons"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.String(500), default="")
    content = db.Column(db.Text, default="")
    video_url = db.Column(db.String(500), default="")
    order = db.Column(db.Integer, default=0, nullable=False)
    duration_minutes = db.Column(db.Integer, default=0)
    is_free_preview = db.Column(db.Boolean, default=False, nullable=False)

    course = db.relationship("Course", back_populates="lessons")
    progress_records = db.relationship(
        "LessonProgress", back_populates="lesson", cascade="all, delete-orphan"
    )

    @property
    def embed_url(self) -> str:
        """Convert common video URLs (YouTube, Vimeo) into embeddable URLs."""
        url = (self.video_url or "").strip()
        if not url:
            return ""
        if "youtube.com/watch" in url:
            vid = url.split("v=")[-1].split("&")[0]
            return f"https://www.youtube.com/embed/{vid}"
        if "youtu.be/" in url:
            vid = url.split("youtu.be/")[-1].split("?")[0]
            return f"https://www.youtube.com/embed/{vid}"
        if "vimeo.com/" in url and "player." not in url:
            vid = url.rstrip("/").split("/")[-1]
            return f"https://player.vimeo.com/video/{vid}"
        return url

    def __repr__(self) -> str:
        return f"<Lesson {self.title}>"
