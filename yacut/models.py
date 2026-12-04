import re
from datetime import datetime
from random import choices

from yacut import db
from yacut.constants import (
    CUSTOM_ID_PATTERN,
    DUPLICATE_SHORT_ID_MESSAGE,
    MAX_ORIGINAL_LINK_LENGTH,
    MAX_SHORT_ID_LENGTH,
    RESERVED_SHORT_IDS,
    SHORT_ID_ALPHABET,
    SHORT_ID_LENGTH,
)


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(
        db.String(MAX_ORIGINAL_LINK_LENGTH),
        nullable=False,
    )
    short = db.Column(
        db.String(MAX_SHORT_ID_LENGTH),
        unique=True,
        nullable=False,
    )
    timestamp = db.Column(
        db.DateTime,
        index=True,
        default=datetime.utcnow,
        nullable=False,
    )

    @classmethod
    def get_unique_short_id(cls):
        while True:
            short_id = ''.join(
                choices(SHORT_ID_ALPHABET, k=SHORT_ID_LENGTH)
            )
            if cls.is_short_id_available(short_id):
                return short_id

    @classmethod
    def is_short_id_available(cls, short_id):
        if short_id in RESERVED_SHORT_IDS:
            return False

        return not cls.query.filter_by(short=short_id).first()

    @staticmethod
    def create(original, short_id=''):
        if (
            not isinstance(short_id, str)
            or len(short_id) > MAX_SHORT_ID_LENGTH
            or (short_id and re.fullmatch(CUSTOM_ID_PATTERN, short_id) is None)
        ):
            raise ValueError('Указано недопустимое имя для короткой ссылки')

        if not short_id:
            short_id = URLMap.get_unique_short_id()
        elif not URLMap.is_short_id_available(short_id):
            raise ValueError(DUPLICATE_SHORT_ID_MESSAGE)

        url_map = URLMap(original=original, short=short_id)
        db.session.add(url_map)
        db.session.commit()
        return url_map
