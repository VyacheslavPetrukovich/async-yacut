from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import (
    DataRequired,
    Length,
    URL,
    ValidationError,
)

from yacut.constants import (
    DISK_PATH_PREFIX,
    INVALID_ORIGINAL_URL_MESSAGE,
    MAX_ORIGINAL_LINK_LENGTH,
    MAX_SHORT_ID_LENGTH,
)


class URLMapForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            DataRequired(message='Обязательное поле.'),
            URL(message=INVALID_ORIGINAL_URL_MESSAGE),
            Length(max=MAX_ORIGINAL_LINK_LENGTH),
        ],
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        render_kw={'maxlength': MAX_SHORT_ID_LENGTH},
    )
    submit = SubmitField('Создать')

    def validate_original_link(self, field):
        if field.errors:
            return

        if field.data.strip().lower().startswith(DISK_PATH_PREFIX):
            raise ValidationError(INVALID_ORIGINAL_URL_MESSAGE)


class FileForm(FlaskForm):
    files = MultipleFileField(
        'Выберите файлы',
        validators=[
            FileRequired(message='Выберите хотя бы один файл.'),
        ],
    )
    submit = SubmitField('Загрузить')
