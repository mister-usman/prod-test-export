# Multi-Restaurant Food Marketplace

Monolithic **Django + React + PostgreSQL** food delivery platform (AutoSAD project 836).

## Architecture Pattern

Pattern: Django + React + PostgreSQL

### Stack

- Frontend: React
- Backend: Django
- Database: PostgreSQL
- Runtime: Docker
- Preview DO Image: 241986798

### Docker Images

- Python: `python:3.13.15-slim`
- Node: `node:24.19.0-alpine`
- Postgres: `postgres:16.15-alpine`
- Nginx: `nginx:1.28.0-alpine`


## Quick start

```bash
docker compose up --build
```

Environment defaults are in `.env.example`. Host ports:

- `BACKEND_PORT` (default `8900`) → backend `8900`
- `PREVIEW_PORT` (default `5179`) → frontend `80`

The frontend nginx proxies `/api/` to `http://backend:8900/api/`.

### Demo accounts (seeded on startup)

| Role | Email | Password |
|------|-------|----------|
| Customer (Marketplace+ demo) | customer@demo.test | CustomerPass123! |
| Restaurant staff | staff@spicehub.test | StaffPass123! |
| Courier | courier@marketplace.test | CourierPass123! |
| Admin | admin@marketplace.test | AdminPass123! |

## Database Migrations

This project uses **Django migrations**.

### Development

```bash
python manage.py makemigrations
python manage.py migrate
```

### Production

Apply versioned migrations only after the database is reachable. Never generate
new migrations, flush, reset, or drop the database during deploy.

```bash
python manage.py migrate --noinput
```

### Creating a migration

```bash
python manage.py makemigrations
```

Inspect existing migration files first. Add a **new** revision for schema
changes. Do not delete, rewrite, squash, or reset existing migrations.

### Applying migrations

```bash
python manage.py migrate
```

Destructive operations (drop column/table, null to required, type changes,
renames) can cause data loss. Prefer add + backfill + later remove, and
document any unavoidable data-loss risk in the migration file.


## Local development (without Docker)

1. Start PostgreSQL with `app` user/database.
2. Backend:

   ```bash
   cd backend
   pip install -r requirements.txt
   cp env.example .env
   python manage.py migrate
   python manage.py seed_demo
   python manage.py runserver 0.0.0.0:8900
   ```

3. Frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   Vite proxies `/api` to `http://localhost:8900`.

## API overview

- `GET /api/health/`
- `POST /api/auth/register/`, `POST /api/auth/login/`
- `GET /api/restaurants/`, `GET /api/restaurants/{id}/menu/`
- Cart: `GET /api/cart/`, `POST /api/cart/add_item/`, `POST /api/cart/checkout/`
- Orders, delivery tasks, support tickets, platform config (RBAC-enforced)

Authentication: JWT (`Authorization: Bearer <token>`).
