from flask_wtf import FlaskForm
from wtforms import TextAreaField, IntegerField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length


class ReviewForm(FlaskForm):
    rating = IntegerField(
        "Оценка", validators=[DataRequired(), NumberRange(min=1, max=5)]
    )
    comment = TextAreaField(
        "Комментарий", validators=[Length(max=2000)]
    )
    submit = SubmitField("Опубликовать отзыв")
