# Архитектура системы

## Стиль

Система построена как **модульный монолит** по принципам **DDD** и **Ports & Adapters**:

- `domain` — сущности, value objects, правила и события;
- `services` — сценарии использования и политики;
- `ports` — интерфейсы репозитория, шины событий и часов;
- `adapters` — реализации портов: in-memory, PostgreSQL, RabbitMQ, системные часы;
- `api` — FastAPI-роутеры и внедрение зависимостей;
- `workers` — фоновые обработчики событий;
- `observability` — метрики Prometheus.

Зависимости направлены внутрь: `domain` и `services` не знают про FastAPI, PostgreSQL и RabbitMQ.

## Контейнеры

Диаграммы:

- [C4 context](c4/context.mmd) — система и внешние участники;
- [C4 container](c4/container.mmd) — клиент, API, worker, БД, RabbitMQ, Valkey и почтовый сервер;
- [ER-модель](data/model.mmd) — таблицы `visitors`, `seats`, `bookings`;
- [структура кода](model.mmd) — краткая ER-схема для обратной совместимости.

Основной поток:

```text
Браузер → Vue SPA → /api → FastAPI → PostgreSQL
                                   └→ RabbitMQ → worker → уведомление
```

## Сценарии

### Просмотр мест

`GET /v1/seats?date=YYYY-MM-DD` возвращает **объект** `{ "items": [...] }`.
Для каждого места считаются `is_available`, `is_fully_booked` и `busy_intervals`
с учётом рабочих часов места и существующих броней.

### Бронирование

`POST /v1/bookings` требует Bearer-токен. Сервис проверяет:

- положительность интервала и минимальную длительность;
- рабочие часы места;
- максимальную длительность;
- отсутствие пересечений;
- что место существует.

При конфликте возвращается `409`, при нарушении правил — `422`.

### Аутентификация

- регистрация `POST /v1/auth/register`;
- вход `POST /v1/auth/token`;
- обновление `POST /v1/auth/refresh`;
- профиль `GET /v1/auth/me`.

Пароли хранятся как PBKDF2-хеши с солью, access- и refresh-токены подписаны JWT.
Просмотр мест публичный, создание брони — только для авторизованных.

### События

При создании брони API публикует `booking.created` в RabbitMQ exchange
`booking.events`. Worker `booking.workers.notifier` подписан на очередь
`booking.notifications` с routing key `booking.*` и подтверждает обработку.

## Данные

Схема PostgreSQL описана в миграции `migrations/versions/4c09c13e267b_initial_schema.py`.
Ключевое ограничение — `EXCLUDE USING gist` по `seat_id` и `tstzrange(starts_at, ends_at)`
для активных броней: пересечения запрещены на уровне БД, а не только в коде.

В демонстрационном профиле API использует in-memory-адаптеры, чтобы запускаться
без внешней БД. PostgreSQL-адаптер и миграция входят в проект и подключаются
заменой зависимости.

## Развёртывание

- `Dockerfile` — многоэтапная сборка с `uv sync --frozen --no-dev`, непривилегированный пользователь;
- `compose.yaml` — API, worker, PostgreSQL, RabbitMQ, Valkey, Mailpit;
- `compose.override.yaml` — режим разработки: bind-mount исходников, `uvicorn --reload`,
  Vite dev server с HMR.

Изменения кода не требуют пересборки контейнеров: исходники монтируются в `api`,
`worker` и `web`. Пересборка нужна только при изменении зависимостей или `Dockerfile`.

## Решения

- [ADR-0001](adr/0001-record-architecture-decisions.md) — фиксация решений;
- [ADR-0002](adr/0002-python-fastapi.md) — Python и FastAPI;
- [ADR-0003](adr/0003-modular-monolith.md) — модульный монолит и Ports & Adapters;
- [ADR-0004](adr/0004-jwt-auth.md) — JWT-аутентификация;
- [ADR-0005](adr/0005-rabbitmq-events.md) — события через RabbitMQ.

## Ограничения текущего этапа

- in-memory-хранилище используется как профиль локальной разработки;
- отмена брони и участники встречи пока не реализованы в API;
- кеширование Valkey подготовлено в конфигурации, но не включено в сценарии;
- e2e- и a11y-тесты настроены, но требуют отдельного запуска.
