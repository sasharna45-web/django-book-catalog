# Каталог книг

Учебный проект на Django для ведения списка книг. Книги можно добавлять, редактировать, удалять и отмечать как прочитанные. В каталоге есть поиск по названию и фильтр по статусу чтения.

## Локальный запуск

Понадобится Python 3.12 или новее. В корне репозитория выполни команды.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

На macOS и Linux вместо `.\.venv\Scripts\python.exe` используй `.venv/bin/python`. Открой [каталог](http://127.0.0.1:8000/books/). SQLite создаст пустую базу после миграций.

## API статистики

`GET /api/books/stats/` возвращает общее число книг и количества по статусам. В пустом каталоге ответ выглядит так.

```json
{"total": 0, "read": 0, "unread": 0}
```

Открой [API в браузере](http://127.0.0.1:8000/api/books/stats/) после запуска сервера.

## Тесты

```powershell
.\.venv\Scripts\python.exe manage.py test
```

Тесты API проверяют HTTP-статус, тип ответа, точные счётчики и сохранность записей после GET.
