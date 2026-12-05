# Booking Service

Сервис бронирования рабочих мест: FastAPI + PostgreSQL + RabbitMQ, клиент на Vue 3.

## Быстрый запуск

Нужен Docker Desktop (или Docker Engine + Compose v2).

```sh
cp .env.example .env
docker compose up --build -d
```

После запуска:

| Сервис | Адрес |
|---|---|
| Клиент | http://localhost:5173 |
| API и Swagger | http://localhost:8080/docs |
| RabbitMQ Management | http://localhost:15672 (booking / booking) |
| Mailpit | http://localhost:8025 |

Проверка:

```sh
curl http://localhost:8080/health
curl "http://localhost:8080/v1/seats?date=2026-12-21"
```

## Горячая перезагрузка при разработке

`compose.override.yaml` подхватывается автоматически. В нём:

- исходники `src/` смонтированы в контейнеры `api` и `worker`;
- API запускается с `uvicorn --reload`;
- клиент запускается через Vite dev server с HMR, папка `frontend/` смонтирована в контейнер.

Поэтому **после изменения кода пересобирать образы не нужно**:

```sh
docker compose up -d
```

Пересборка нужна только после изменения `Dockerfile`, `pyproject.toml` или `uv.lock`:

```sh
docker compose up -d --build
```

## Миграции и seed-данные

```sh
docker compose exec api python -m alembic upgrade head
docker compose exec -T db psql -U booking -d booking < seeds/01_seats.sql
docker compose exec -T db psql -U booking -d booking < seeds/02_visitors.sql
```

## Локальный запуск без Docker

```sh
uv sync
uv run uvicorn booking.app:create_app --factory --reload --port 8080
```

Клиент:

```sh
cd frontend
npm ci
npm run dev
```

В `.env` для локального запуска замените хосты `db`, `broker`, `cache` на `localhost`
и укажите свободные порты.

## Тесты и проверки

```sh
uv run pytest
cd frontend && npm run build
```

## Структура

```text
src/booking/
├── domain/         сущности, правила, события
├── services/       сценарии, политики, пароли и токены
├── ports/          интерфейсы репозитория, шины событий, часов
├── adapters/       in-memory и PostgreSQL, RabbitMQ, системные часы
├── api/            FastAPI-роутеры, зависимости, безопасность
├── workers/        обработчик событий RabbitMQ
├── observability/  метрики Prometheus
├── app.py          сборка приложения
└── __main__.py     точка входа python -m booking
frontend/           Vue 3 + Vite + Pinia
migrations/         Alembic
seeds/              SQL для разработки
docs/               требования, C4, ADR, API, модель данных
```

## API

- `POST /v1/auth/register`
- `POST /v1/auth/token`
- `POST /v1/auth/refresh`
- `GET /v1/auth/me`
- `GET /v1/seats?date=YYYY-MM-DD` — публичный список мест, ответ `{ "items": [...] }`
- `POST /v1/bookings` — создание брони, требуется Bearer-токен

Описание контракта: `docs/api/openapi.yaml` и Swagger.
