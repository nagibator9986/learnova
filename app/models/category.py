from app.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    icon = db.Column(db.String(40), default="book")
    description = db.Column(db.String(255), default="")

    courses = db.relationship("Course", back_populates="category")

    def __repr__(self) -> str:
        return f"<Category {self.name}>"
