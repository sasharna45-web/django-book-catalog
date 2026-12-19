# Каталог книг

Учебный проект на Django для ведения списка книг. Книги можно добавлять, редактировать, удалять и отмечать как прочитанные. В каталоге есть поиск по названию и фильтр по статусу чтения.

## Обязательные переменные окружения

```bash
cp .env.example .env
```

В созданном `.env` нужно заменить `settings_key` на свой локальный ключ.

## Локальный запуск

Понадобится Python 3.12 или новее. В корне репозитория выполни команды.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

На macOS и Linux вместо `.\.venv\Scripts\python.exe` используй `.venv/bin/python`. Открой [каталог](http://127.0.0.1:8000/books/). SQLite создаст пустую базу после миграций.

## Запуск через Docker Compose

Из корня проекта выполни команды.

```bash
docker build -t my-book:1.0 .
docker compose up
```
После запуска открой [каталог в контейнере](http://127.0.0.1:9010/books/).

## API статистики

`GET /api/books/stats/` возвращает общее число книг и количества по статусам. В пустом каталоге ответ выглядит так.

```json
{"total": 0, "read": 0, "unread": 0}
```

Открой [API в браузере](http://127.0.0.1:8000/api/books/stats/) после запуска сервера.

## API детального обзора книги
Например, для книги с ID 4 ответ выглядит так
`GET /api/books/4/` возвращает информацию о книге
Пример:
```json
{"id": 4, "title": "Дюна", "is_read": true}
```

## API частичного редактирования полей
`PATCH /api/books/4/` меняет статус прочтения. Отправь {"is_read": false} с Content-Type: application/json, чтобы отметить книгу непрочитанной. При успехе API вернёт 200 и обновлённые данные книги.


## Тесты

```powershell
.\.venv\Scripts\python.exe manage.py test
```
Тесты API проверяют HTTP-статус, тип ответа, точные счётчики и сохранность записей после GET. Тесты проверяют 404 для отсутствующей книги и 400 для тела null и строкового значения is_read. API возвращает JSON с ошибкой.
