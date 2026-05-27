from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    DecimalField,
    BooleanField,
    IntegerField,
    SubmitField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional, URL

from app.models import CourseLevel, Category


class CourseForm(FlaskForm):
    title = StringField(
        "Название курса", validators=[DataRequired(), Length(min=4, max=160)]
    )
    short_description = StringField(
        "Краткое описание",
        validators=[DataRequired(), Length(min=10, max=280)],
    )
    description = TextAreaField(
        "Полное описание", validators=[DataRequired(), Length(min=30)]
    )
    category_id = SelectField("Категория", coerce=int)
    level = SelectField("Уровень", choices=CourseLevel.choices())
    price = DecimalField(
        "Цена (₸)",
        places=2,
        rounding=None,
        default=0,
        validators=[Optional(), NumberRange(min=0, max=1_000_000)],
    )
    language = StringField("Язык", default="Русский", validators=[Length(max=20)])
    cover = FileField(
        "Обложка",
        validators=[FileAllowed({"png", "jpg", "jpeg", "webp", "gif"})],
    )
    is_published = BooleanField("Опубликовать")
    submit = SubmitField("Сохранить курс")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        cats = Category.query.order_by(Category.name).all()
        self.category_id.choices = [(0, "— Без категории —")] + [
            (c.id, c.name) for c in cats
        ]


class LessonForm(FlaskForm):
    title = StringField(
        "Название урока", validators=[DataRequired(), Length(min=3, max=180)]
    )
    description = TextAreaField(
        "Краткое описание", validators=[Length(max=500)]
    )
    content = TextAreaField("Текст урока / материалы")
    video_url = StringField(
        "Видео (YouTube/Vimeo URL)",
        validators=[Optional(), URL(), Length(max=500)],
    )
    duration_minutes = IntegerField(
        "Длительность (мин)",
        default=10,
        validators=[Optional(), NumberRange(min=0, max=1000)],
    )
    order = IntegerField(
        "Порядок", default=1, validators=[Optional(), NumberRange(min=1, max=999)]
    )
    is_free_preview = BooleanField("Бесплатный превью-урок")
    submit = SubmitField("Сохранить урок")
