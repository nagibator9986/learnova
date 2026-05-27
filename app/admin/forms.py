from flask_wtf import FlaskForm
from sqlalchemy import func
from wtforms import StringField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length, Email, ValidationError

from app.models import Category, UserRole


class CategoryForm(FlaskForm):
    name = StringField("Название", validators=[DataRequired(), Length(min=2, max=80)])
    icon = StringField("Иконка (emoji)", default="📚", validators=[Length(max=40)])
    description = StringField("Описание", validators=[Length(max=255)])
    submit = SubmitField("Сохранить категорию")

    def validate_name(self, field):
        name = field.data.strip()
        if Category.query.filter(func.lower(Category.name) == name.lower()).first():
            raise ValidationError("Категория с таким названием уже существует.")


class UserAdminForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    full_name = StringField(
        "Полное имя", validators=[DataRequired(), Length(min=2, max=120)]
    )
    role = SelectField("Роль", choices=UserRole.choices())
    is_active = BooleanField("Активен")
    submit = SubmitField("Сохранить пользователя")
