import os

from app import create_app, db
from app.models import User, Category, Course, Lesson, Enrollment, LessonProgress, Review

app = create_app()
application = app


@app.shell_context_processor
def make_shell_context():
    return {
        "db": db,
        "User": User,
        "Category": Category,
        "Course": Course,
        "Lesson": Lesson,
        "Enrollment": Enrollment,
        "LessonProgress": LessonProgress,
        "Review": Review,
    }


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0").lower() in {"1", "true", "yes", "on"}
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port, debug=debug)
