from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, EqualTo


class ProfileForm(FlaskForm):
    full_name = StringField(
        "Полное имя", validators=[DataRequired(), Length(min=2, max=120)]
    )
    bio = TextAreaField("О себе", validators=[Length(max=1000)])
    avatar = FileField(
        "Аватар", validators=[FileAllowed({"png", "jpg", "jpeg", "webp", "gif"})]
    )
    submit = SubmitField("Сохранить изменения")


class PasswordForm(FlaskForm):
    current_password = PasswordField(
        "Текущий пароль", validators=[DataRequired()]
    )
    new_password = PasswordField(
        "Новый пароль", validators=[DataRequired(), Length(min=6, max=128)]
    )
    confirm = PasswordField(
        "Подтвердите пароль",
        validators=[DataRequired(), EqualTo("new_password", message="Пароли не совпадают")],
    )
    submit = SubmitField("Сменить пароль")
