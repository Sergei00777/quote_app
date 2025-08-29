from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SubmitField
from wtforms.validators import DataRequired, ValidationError

class QuoteForm(FlaskForm):
    text = TextAreaField('Текст цитаты', validators=[DataRequired()])
    source = StringField('Источник', validators=[DataRequired()])
    weight = IntegerField('Вес', default=1)
    submit = SubmitField('Добавить цитату')