# Price Tracker

Price Tracker is a service for monitoring product prices across different stores and tracking currency rates (UAH, USD, EUR, PLN).

## Features

- Collect product prices from integrated stores asynchronously using `PriceManager`
- Store historical prices and daily statistics
- Convert prices to different currencies using NBU API
- Product list view with price range and trend (up / down / stable)
- Product detail view:
  - Show all store prices for today
  - Show price history with charts
- Set up email alerts if the price drops below a specified value

## Technologies

- Python 3.13, Django, Django REST Framework
- PostgreSQL
- Celery + Celery Beat for asynchronous and periodic tasks
- Docker & Docker Compose for local deployment
- drf-spectacular for OpenAPI documentation

## Installation & Running

1. Clone the repository:

```bash
git clone <repo-url>
cd price_tracker
```

2. Create a .env file with database and email settings:

POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_HOST=
POSTGRES_PORT=5432

3. Run using Docker Compose:
```bash
docker compose up --build
```

## Services will be available on:
- API: http://localhost:8000/api/
- Swagger / OpenAPI docs: http://localhost:8000/api/docs/