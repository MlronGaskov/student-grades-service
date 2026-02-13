# Student Grades Service

### Запуск
```
docker compose up -d --build

curl -X POST "http://localhost:8000/upload-grades" \
    -F "file=@./tests/csv_data/students_grades.csv"

curl -X GET "http://localhost:8000/students/more-than-3-twos"

curl -X GET "http://localhost:8000/students/less-than-5-twos"

docker compose down -v
```

- PostgreSQL: `localhost:5432`
- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`

### БД

Нормализовал в 3 таблицы: таблица фактов **grades** и две таблицы измерений **students** и **groups**.

- [app/alembic](app/alembic) миграции на Alembic через DDL (без ORM)
- [app/db.py](app/db.py) запросы на вставку данных и генерацию отчётов через DML (без ORM)
- [tests/test_db.py](tests/test_db.py) тестирование с поднятием БД в PostgresContainer и миграциями

### Парсер

Проверка на ошибки в заголовке и в данных с указанием проблемной строки но без детализации.

- [app/parser.py](app/parser.py) реализация
- [tests/test_parser.py](tests/test_parser.py) тесты парсинга файлов из csv_data плюс тест на парсинг большого файла

### API

- [app/api.py](app/api.py) реализация
- [tests/test_api.py](tests/test_api.py) интеграционные тесты импорта файлов из csv_data плюс тест на импорт большого файла

### Развёртывание

- [Dockerfile](Dockerfile) сборка образа
- [docker-compose.yml](docker-compose.yml) 3 сервиса: 1) PostgreSQL; 2) FastAPI приложение; 3) накатывание миграций

### Технологии
- **Python 3.13**
- **FastAPI** - REST API
- **Uvicorn** - ASGI сервер
- **PostgreSQL** - база данных
- **psycopg3** - драйвер PostgreSQL, работа через SQL-запросы (без ORM)
- **Pydantic** - схемы и валидация данных
- **Alembic** - миграции БД (DDL через op.execute)
- **Docker / Docker Compose** - контейнеризация приложения и БД
- **Testcontainers** - PostgreSQL в контейнере для интеграционных тестов
