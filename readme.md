# YaCut

Сервис сокращения ссылок и загрузки файлов на Яндекс Диск.

## Как запустить проект

Клонируйте репозиторий и откройте его корневую папку в терминале. Проект проверен на Python 3.12.

### 1. Создайте и активируйте виртуальное окружение

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux и macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

Установите зависимости в активированном окружении.

```text
python -m pip install -r requirements.txt
```

### 2. Задайте настройки

Создайте файл `.env` в корне проекта и подставьте свой секретный ключ и токен приложения Яндекс Диска. Токен нужен для загрузки и скачивания файлов через `/files`.

```dotenv
SECRET_KEY=your_secret_key
DATABASE_URI=sqlite:///db.sqlite3
DISK_TOKEN=your_yandex_disk_token
```

### 3. Создайте базу данных

Откройте консоль Flask.

```text
python -m flask --app yacut shell
```

Выполните в ней следующие команды. База SQLite будет создана в `instance/db.sqlite3`.

```python
from yacut import db

db.create_all()
exit()
```

### 4. Запустите приложение

```text
python -m flask --app yacut run
```

Главная страница доступна по адресу `http://127.0.0.1:5000`, загрузка файлов — по адресу `http://127.0.0.1:5000/files`. Контракт API описан в [openapi.yml](openapi.yml).

## Как запустить проверки

```text
python -m pytest
python -m flake8 yacut
```
