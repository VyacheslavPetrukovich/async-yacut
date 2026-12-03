import re

from flask import jsonify, request, url_for

from . import app, db
from .constants import (
    CUSTOM_ID_PATTERN,
    DISK_PATH_PREFIX,
    DUPLICATE_SHORT_ID_MESSAGE,
    INVALID_ORIGINAL_URL_MESSAGE,
    MAX_SHORT_ID_LENGTH,
)
from .error_handlers import InvalidAPIUsage
from yacut.models import URLMap
from yacut.yandex_disk import resolve_target_url


@app.route('/api/id/<short_id>/')
async def get_original_url(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first()
    if url_map is None:
        raise InvalidAPIUsage('Указанный id не найден', 404)

    target_url = await resolve_target_url(
        url_map.original, app.config['DISK_TOKEN']
    )
    return jsonify(url=target_url), 200


@app.route('/api/id/', methods=['POST'])
def create_short_url():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise InvalidAPIUsage('Отсутствует тело запроса')

    original = data.get('url')
    if not isinstance(original, str) or not original.strip():
        raise InvalidAPIUsage('"url" является обязательным полем!')
    if original.strip().lower().startswith(DISK_PATH_PREFIX):
        raise InvalidAPIUsage(INVALID_ORIGINAL_URL_MESSAGE)

    short_id = data.get('custom_id', '')
    if (
        not isinstance(short_id, str)
        or len(short_id) > MAX_SHORT_ID_LENGTH
        or (short_id and re.fullmatch(CUSTOM_ID_PATTERN, short_id) is None)
    ):
        raise InvalidAPIUsage('Указано недопустимое имя для короткой ссылки')

    if not short_id:
        short_id = URLMap.get_unique_short_id()
    elif not URLMap.is_short_id_available(short_id):
        raise InvalidAPIUsage(DUPLICATE_SHORT_ID_MESSAGE)

    url_map = URLMap(original=original, short=short_id)
    db.session.add(url_map)
    db.session.commit()

    short_link = url_for(
        'redirect_view', short_id=url_map.short, _external=True
    )

    return jsonify(url=original, short_link=short_link), 201
