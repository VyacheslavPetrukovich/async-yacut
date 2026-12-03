from datetime import datetime
from random import choices

from yacut import db
from yacut.constants import (
    MAX_ORIGINAL_LINK_LENGTH,
    MAX_SHORT_ID_LENGTH,
    SHORT_ID_ALPHABET,
    SHORT_ID_LENGTH,
    RESERVED_SHORT_IDS,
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
            if cls.query.filter_by(short=short_id).first() is None:
                return short_id

    @classmethod
    def is_short_id_available(cls, short_id):
        if short_id in RESERVED_SHORT_IDS:
            return False

        return cls.query.filter_by(short=short_id).first() is None
