from http import HTTPStatus

from flask import jsonify, request, url_for

from . import app
from .constants import DISK_PATH_PREFIX, INVALID_ORIGINAL_URL_MESSAGE
from .error_handlers import InvalidAPIUsage
from yacut.models import URLMap
from yacut.yandex_disk import resolve_target_url


@app.route('/api/id/<short_id>/')
async def get_original_url(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first()
    if url_map is None:
        raise InvalidAPIUsage('Указанный id не найден', HTTPStatus.NOT_FOUND)

    target_url = await resolve_target_url(
        url_map.original, app.config['DISK_TOKEN']
    )
    return jsonify(url=target_url), HTTPStatus.OK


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

    try:
        url_map = URLMap.create(original, data.get('custom_id', ''))
    except ValueError as error:
        raise InvalidAPIUsage(str(error)) from error

    short_link = url_for(
        'redirect_view', short_id=url_map.short, _external=True
    )

    return jsonify(url=original, short_link=short_link), HTTPStatus.CREATED
