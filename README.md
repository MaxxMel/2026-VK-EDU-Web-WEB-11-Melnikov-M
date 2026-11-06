# AskPupkin

Учебный Django-проект с вопросами и ответами.

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Сайт будет доступен по адресу <http://127.0.0.1:8000/>.

## Запуск через Docker Compose

```bash
docker compose up --build
```

Сайт будет доступен по адресу <http://127.0.0.1:8000/>.
