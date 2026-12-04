from flask import redirect, render_template, url_for

from yacut import app, db
from yacut.constants import DISK_PATH_PREFIX
from yacut.forms import FileForm, URLMapForm
from yacut.models import URLMap
from yacut.yandex_disk import resolve_target_url, upload_files


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = URLMapForm()
    short_link = None

    if form.validate_on_submit():
        short_id = form.custom_id.data or ''
        if not short_id.strip():
            short_id = ''

        try:
            url_map = URLMap.create(form.original_link.data, short_id)
        except ValueError as error:
            form.custom_id.errors.append(str(error))
        else:
            short_link = url_for(
                'redirect_view', short_id=url_map.short, _external=True
            )

    return render_template('index.html', form=form, short_link=short_link)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = FileForm()
    rows = []

    if form.validate_on_submit():
        files = form.files.data
        results = await upload_files(files, app.config['DISK_TOKEN'])

        for file, result in zip(files, results):
            if not isinstance(result, str):
                form.files.errors.append(
                    f'Не удалось загрузить файл «{file.filename}».'
                )
                continue

            short_id = URLMap.get_unique_short_id()
            url_map = URLMap(
                original=f'{DISK_PATH_PREFIX}{result}', short=short_id
            )
            db.session.add(url_map)

            short_link = url_for(
                'redirect_view', short_id=short_id, _external=True
            )
            rows.append((file.filename, short_link))

        db.session.commit()

    return render_template('files.html', form=form, rows=rows)


@app.route('/<short_id>')
async def redirect_view(short_id):
    url_map = URLMap.query.filter_by(short=short_id).first_or_404()
    target_url = await resolve_target_url(
        url_map.original, app.config['DISK_TOKEN']
    )
    return redirect(target_url)
