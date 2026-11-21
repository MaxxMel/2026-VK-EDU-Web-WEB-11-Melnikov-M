# AskPupkin

Учебный Django-проект с вопросами и ответами.

## Локальный запуск

Требуется PostgreSQL 15 или новее. Создайте пользователя и базу с параметрами из
`.env.local`:

```bash
createuser -P askpupkin
createdb -O askpupkin askpupkin
```

Подготовьте окружение и запустите проект:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env.local
# Укажите в .env.local реальные локальные параметры PostgreSQL.
python manage.py migrate
python manage.py runserver
```

Сайт будет доступен по адресу <http://127.0.0.1:8000/>.
Административная панель — <http://127.0.0.1:8000/admin/>.

Суперпользователь создаётся командой:

```bash
python manage.py createsuperuser
```

## Запуск через Docker Compose

```bash
docker compose up --build
```

Сайт будет доступен по адресу <http://127.0.0.1:8000/>.

## Тестовые данные

Команда создаёт `ratio` пользователей и тегов, `ratio * 10` вопросов,
`ratio * 100` ответов и `ratio * 200` оценок:

```bash
python manage.py fill_db 10000
```

Для быстрой локальной проверки используйте небольшой коэффициент:

```bash
python manage.py fill_db 10
```
