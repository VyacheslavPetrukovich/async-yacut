from flask_wtf import FlaskForm
from flask_wtf.file import FileRequired, MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    Regexp,
    URL,
    ValidationError,
)

from yacut.constants import (
    CUSTOM_ID_PATTERN,
    DISK_PATH_PREFIX,
    DUPLICATE_SHORT_ID_MESSAGE,
    INVALID_ORIGINAL_URL_MESSAGE,
    MAX_ORIGINAL_LINK_LENGTH,
    MAX_SHORT_ID_LENGTH,
)
from yacut.models import URLMap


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
        validators=[
            Optional(),
            Length(max=MAX_SHORT_ID_LENGTH),
            Regexp(
                CUSTOM_ID_PATTERN,
                message='Можно использовать только латинские буквы и цифры.',
            ),
        ],
    )
    submit = SubmitField('Создать')

    def validate_original_link(self, field):
        if field.errors:
            return

        if field.data.strip().lower().startswith(DISK_PATH_PREFIX):
            raise ValidationError(INVALID_ORIGINAL_URL_MESSAGE)

    def validate_custom_id(self, field):
        if not field.data or field.errors:
            return

        if not URLMap.is_short_id_available(field.data):
            raise ValidationError(DUPLICATE_SHORT_ID_MESSAGE)


class FileForm(FlaskForm):
    files = MultipleFileField(
        'Выберите файлы',
        validators=[
            FileRequired(message='Выберите хотя бы один файл.'),
        ],
    )
    submit = SubmitField('Загрузить')
