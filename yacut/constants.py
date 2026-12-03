from string import ascii_letters, digits


MAX_ORIGINAL_LINK_LENGTH = 256
MAX_SHORT_ID_LENGTH = 16
SHORT_ID_LENGTH = 6
SHORT_ID_ALPHABET = ascii_letters + digits
CUSTOM_ID_PATTERN = r'^[A-Za-z0-9]+$'
DISK_PATH_PREFIX = 'disk:'
DUPLICATE_SHORT_ID_MESSAGE = (
    'Предложенный вариант короткой ссылки уже существует.'
)
INVALID_ORIGINAL_URL_MESSAGE = 'Введите корректный URL.'
RESERVED_SHORT_IDS = ('files',)
