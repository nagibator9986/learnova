from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

from app.models import User, UserRole


class LoginForm(FlaskForm):
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(max=120)]
    )
    password = PasswordField("Пароль", validators=[DataRequired()])
    remember = BooleanField("Запомнить меня")
    submit = SubmitField("Войти")


class RegisterForm(FlaskForm):
    full_name = StringField(
        "Полное имя", validators=[DataRequired(), Length(min=2, max=120)]
    )
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(max=120)]
    )
    role = SelectField(
        "Я хочу",
        choices=[
            (UserRole.STUDENT.value, "Учиться (студент)"),
            (UserRole.INSTRUCTOR.value, "Преподавать (инструктор)"),
        ],
        default=UserRole.STUDENT.value,
    )
    password = PasswordField(
        "Пароль", validators=[DataRequired(), Length(min=6, max=128)]
    )
    confirm = PasswordField(
        "Повторите пароль",
        validators=[DataRequired(), EqualTo("password", message="Пароли не совпадают")],
    )
    submit = SubmitField("Создать аккаунт")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower().strip()).first():
            raise ValidationError("Этот email уже зарегистрирован.")
