# Перевод чисел между системами счисления

Серверное приложение лабораторной №4 по дисциплине ТРПО. Переводит целое неотрицательное число из системы счисления с основанием P в систему с основанием Q (от 2 до 16), сохраняет историю переводов и ограничивает доступ по ролям.

Репозиторий: https://github.com/caratelyl/trpo_lab3

Клиент и сервер лабораторной №3 (`trpo_lab3/client.py`, `trpo_lab3/server.py`) обмениваются JSON по TCP на `127.0.0.1:5000`. HTTP API лабораторной №4 использует ту же функцию перевода и работает рядом, эти два файла не заменяют.

## Автор

Шило Григорий Андреевич, группа 2520.

## Технологии

- Python 3.14
- Django 6.1 и Django REST Framework (эндпоинты подключены через `DefaultRouter` в `trpo_lab3/api/urls.py`)
- drf-spectacular и Swagger UI: документация на `/api/docs`, спецификация в `trpo_lab3/openapi.yaml`
- PostgreSQL 18, доступ через psycopg
- База `numsys`, схемы `auth` и `converter`

## Запуск

Команды для PowerShell из корня репозитория. Нужен запущенный PostgreSQL. Пользователь `psql` — `postgres`, пароль задаётся переменной окружения и в репозиторий не входит.

```powershell
cd trpo_lab3
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Создание базы, таблиц и начальных данных. Если `psql` не находится, укажите полный путь `C:\Program Files\PostgreSQL\18\bin\psql.exe`.

```powershell
$env:PGPASSWORD = "<пароль пользователя postgres>"
psql -U postgres -h localhost -v ON_ERROR_STOP=1 -f sql\01_create_database.sql
psql -U postgres -h localhost -d numsys -v ON_ERROR_STOP=1 -f sql\02_schema.sql
psql -U postgres -h localhost -d numsys -v ON_ERROR_STOP=1 -f sql\03_seed.sql
```

Повторный запуск первого скрипта удаляет базу `numsys` и создаёт её заново.

```powershell
$env:POSTGRES_PASSWORD = "<пароль пользователя postgres>"
.\.venv\Scripts\python.exe manage.py runserver
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/api/docs
- Схема OpenAPI: http://127.0.0.1:8000/api/schema?format=yaml

Сокетное приложение лабораторной №3 запускается отдельно, в двух терминалах:

```powershell
.\.venv\Scripts\python.exe server.py
.\.venv\Scripts\python.exe client.py
```

## Учётные записи

Пароли в базе хранятся как хеш PBKDF2.

| Роль | Имя | Пароль | id |
|---|---|---|---|
| Администратор | admin | admin123 | 1 |
| Пользователь | user | user123 | 2 |

После входа идентификатор передаётся заголовком `X-User-Id`. Пути `/api/admin` доступны только роли `admin`.

С одного IP допускается 5 запросов за 60 секунд. Шестой ответ — **429** и заголовок `Retry-After`. Страницы `/api/docs` и `/api/schema` в лимит не входят.

## Примеры запросов

Вход администратора:

```http
POST http://127.0.0.1:8000/api/auth/login
Content-Type: application/json

{"username": "admin", "password": "admin123"}
```

Ответ **200**: `{"data": {"id": 1, "username": "admin", "role": "admin"}}`. Неверный пароль — **401**.

Перевод числа. Заголовок `X-User-Id` — это `id` из ответа на вход.

```http
POST http://127.0.0.1:8000/api/convert
Content-Type: application/json
X-User-Id: 1

{"number": "FF", "p": 16, "q": 2}
```

Ответ **201**, поле `result` равно `11111111`. Недопустимая цифра или основание вне диапазона 2–16 — **400**. Без заголовка `X-User-Id` — **403**.

Свои переводы:

```http
GET http://127.0.0.1:8000/api/conversions
X-User-Id: 1
```

Все учётные записи и все переводы, только для администратора:

```http
GET http://127.0.0.1:8000/api/admin/users
X-User-Id: 1
```

```http
GET http://127.0.0.1:8000/api/admin/conversions
X-User-Id: 1
```

Тот же список пользователей с `X-User-Id: 2` возвращает **403**: роли `user` недостаточно.
