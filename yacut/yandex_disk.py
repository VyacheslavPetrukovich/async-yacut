import asyncio
from random import choices
from urllib.parse import unquote

import aiohttp
from aiohttp.payload import BufferedReaderPayload

from yacut.constants import DISK_PATH_PREFIX, SHORT_ID_ALPHABET


DISK_RESOURCES_URL = 'https://cloud-api.yandex.net/v1/disk/resources'
REQUEST_UPLOAD_URL = f'{DISK_RESOURCES_URL}/upload'
DOWNLOAD_LINK_URL = f'{DISK_RESOURCES_URL}/download'


async def get_disk_href(session, token, disk_path, request_url):
    async with session.get(
        request_url,
        params={'path': disk_path},
        headers={'Authorization': f'OAuth {token}'},
        timeout=aiohttp.ClientTimeout(total=5),
    ) as response:
        response.raise_for_status()
        data = await response.json()
        return data['href']


async def upload_file(session, token, disk_path, file):
    upload_url = await get_disk_href(
        session, token, disk_path, REQUEST_UPLOAD_URL
    )

    payload = BufferedReaderPayload(file.stream, disposition=None)
    async with session.put(upload_url, data=payload) as response:
        response.raise_for_status()
        location = response.headers['Location']

    saved_path = unquote(location).removeprefix('/disk')
    await get_disk_href(session, token, saved_path, DOWNLOAD_LINK_URL)
    return saved_path


async def upload_files(files, token):
    async with aiohttp.ClientSession() as session:
        uploads = []
        for file in files:
            filename = file.filename.replace('\\', '/').split('/')[-1]
            prefix = ''.join(choices(SHORT_ID_ALPHABET, k=12))
            disk_path = 'app:/' + f'{prefix}_{filename}'
            uploads.append(upload_file(session, token, disk_path, file))

        return await asyncio.gather(*uploads, return_exceptions=True)


async def resolve_target_url(original, token):
    if not original.startswith(DISK_PATH_PREFIX):
        return original

    disk_path = original.removeprefix(DISK_PATH_PREFIX)
    async with aiohttp.ClientSession() as session:
        return await get_disk_href(
            session, token, disk_path, DOWNLOAD_LINK_URL
        )
