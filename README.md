# Crypto Tracker DevOps

Приложение периодически получает цены `BTCUSDT` и `ETHUSDT` с биржи Binance, сохраняет их в PostgreSQL и предоставляет REST API для чтения данных.

## Infrastructure & DevOps:

- Linux (Ubuntu Server)
- Docker
- Docker Compose

## Backend:
- Python 
- FastAPI  
- SQLAlchemy
- Alembic
- httpx

## Database & Message Broker:
- PostgreSQL
- Redis

## Background Tasks:
- Celery Worker
- Celery Beat

## Структура проекта

```
crypto-tracker-devops
├─ alembic.ini
├─ app
│  ├─ api
│  │  └─ routes
│  │     └─ price.py
│  ├─ celery_app.py
│  ├─ core
│  │  ├─ base.py
│  │  ├─ config.py
│  │  └─ db.py
│  ├─ main.py
│  ├─ models
│  │  └─ price.py
│  ├─ repositories
│  │  └─ price_repository.py
│  ├─ schemas
│  │  └─ price.py
│  ├─ services
│  │  ├─ binance_client.py
│  │  └─ price_service.py
│  └─ tasks
│     └─ price_tasks.py
├─ migrations
│  ├─ env.py
│  ├─ README
│  ├─ script.py.mako
│  └─ versions
│     ├─ 17f51225672e_create_price_table.py
│     └─ e4865aa9c146_change_price_scale_to_2.py
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
└── README.md
```

## .env.example
```
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_HOST=db
POSTGRES_PORT=5432
POSTGRES_DB=crypto_db
REDIS_URL=redis://redis:6379/0
```

# Развёртывание

## Требования:
- Git
- Docker Engine или Docker Desktop
- Docker Compose v2

**Для запуска:** 
После этого приложение будет получать цены каждую минуту.
```bash
git clone https://github.com/Alex-Domini/crypto-tracker-devops.git  # Клонирование репозитория
cd crypto-tracker-devops  # Переход в директорию проекта
cp .env.example .env  # Создание файла переменных окружения
docker compose up -d --build  # Сборка образов и запуск контейнеров
docker compose ps  # Проверка состояния контейнеров
docker compose logs -f  # Просмотр логов приложения
```

**Управление контейнерами**
```bash
docker compose ps  # Проверка состояния контейнеров
docker compose logs -f  # Просмотр логов в реальном времени
docker compose restart  # Перезапуск сервисов
docker compose stop  # Остановка сервисов
docker compose start  # Запуск остановленных сервисов
docker compose down  # Остановка и удаление контейнеров и сетей проекта
docker compose top  # Просмотр процессов внутри контейнеров
docker stats  # Мониторинг потребления ресурсов контейнерами
```

Документация API: http://127.0.0.1:8000/docs

## API

### GET /prices/history

Вся история цен по тикеру.

```
GET /prices/history?ticker=BTCUSDT
```

```json
[
  { "ticker": "BTCUSDT", "price": 67423.5, "timestamp": 1746613200 },
  { "ticker": "BTCUSDT", "price": 67318.0, "timestamp": 1746613140 }
]
```

### GET /prices/latest

Последняя цена по тикеру.

```
GET /prices/latest?ticker=ETHUSDT
```

```json
{ "ticker": "ETHUSDT", "price": 3182.75, "timestamp": 1746613200 }
```

### GET /prices/date_range

Цены по тикеру в диапазоне дат.

```
GET /prices/date_range?ticker=BTCUSDT&date_from=2026-05-01&date_to=2026-05-10
```

```json
[
  { "ticker": "BTCUSDT", "price": 67423.5, "timestamp": 1746613200 }
]
```

## Архитектурные решения

**BinanceClient** — отдельный класс для работы с внешним API биржи. Изолирует HTTP-логику от бизнес-логики.

**Repository / Service** — `PriceRepository` отвечает за SQL-запросы, `PriceService` — за сценарий получения и сохранения цен. Снижает связность и упрощает тестирование.

**Celery** — периодические задачи через Celery Beat + worker. Beat формирует расписание, worker выполняет задачи.

**UNIX timestamp** — поле `timestamp` хранится в формате UNIX timestamp согласно требованиям задания.

**Pydantic-схема ответа** — публичный ответ не содержит внутреннего `id`, чтобы не раскрывать детали реализации таблицы.

**Формат дат в API** — фильтрация принимает `YYYY-MM-DD`, внутри конвертируется в UNIX timestamp. Удобно для клиента, совместимо с форматом хранения.
