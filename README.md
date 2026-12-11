# Event Ticket Booking System

A small, full-stack event ticket booking system built test-first for the
Incubyte assessment.

- **Backend:** FastAPI, SQLAlchemy 2.0, Alembic (SQLite by default), JWT auth
- **Frontend:** React 18, Vite, Tailwind CSS

The original design and implementation plan lives in [docs/plan.md](docs/plan.md).

## Features

- Email/password registration and login with bcrypt hashing and JWT bearer tokens
- Role-based access: regular users and admins (admin seeded via script)
- Admin event management: create, update, delete events and add seat inventory
- Event browsing and search by keyword, venue, category, date range and price
- Atomic booking that never oversells, even under concurrent requests
- "My bookings" listing with cancellation that restores seats
- Consistent error envelope, CORS, and a health check

## Project layout

```
backend/
  app/
    routers/        HTTP endpoints
    services/       business rules and orchestration
    repositories/   database queries
    models/         SQLAlchemy models
    schemas/        Pydantic request/response models
    clock.py        injectable clock (deterministic tests)
    security.py     hashing, JWT, current-user/admin dependencies
    errors.py       error envelope + exception handlers
    config.py       settings (environment / .env)
    main.py         application factory (CORS, routers)
  alembic/          database migrations
  scripts/          seed_admin.py
  tests/            pytest suite (API, unit, concurrency)
frontend/
  src/
    api/            fetch client + endpoint wrappers
    components/     NavBar, EventCard, BookingDialog, ProtectedRoute
    context/        AuthContext
    lib/            formatting helpers
    pages/          Home, Login, Register, Events, MyBookings, Admin
docs/plan.md        design and implementation plan
```

## Getting started

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Optional: copy .env.example to .env and adjust values
alembic upgrade head
python -m scripts.seed_admin

uvicorn app.main:app --reload
```

- API: <http://localhost:8000>
- Interactive docs: <http://localhost:8000/docs>
- Health: `GET /api/health`

The seed script creates (or promotes) an admin from
`ADMIN_EMAIL` / `ADMIN_PASSWORD`. Defaults are `admin@example.com` /
`admin-password` — override them for anything beyond local use.

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Opens at <http://localhost:5173> and talks to `VITE_API_URL`
(default `http://localhost:8000`). Build for production with `npm run build`.

## Environment variables

Backend (read from the environment or `backend/.env`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./event_booking.db` | SQLAlchemy database URL |
| `JWT_SECRET` | `dev-secret-change-me` | Token signing key (change in production) |
| `JWT_ALGORITHM` | `HS256` | JWT algorithm |
| `JWT_EXPIRY_MINUTES` | `60` | Access token lifetime |
| `ADMIN_EMAIL` | `admin@example.com` | Seed admin email |
| `ADMIN_PASSWORD` | `admin-password` | Seed admin password |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |

Frontend (read from `frontend/.env`):

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_URL` | `http://localhost:8000` | Backend base URL |

## API

| Method | Path | Auth | Description |
| --- | --- | --- | --- |
| GET | `/api/health` | Public | Health check |
| POST | `/api/auth/register` | Public | Create a user |
| POST | `/api/auth/login` | Public | Obtain a bearer token + user |
| GET | `/api/events` | User | List upcoming events |
| GET | `/api/events/search` | User | Search (`q`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`) |
| POST | `/api/events` | Admin | Create an event |
| PUT | `/api/events/{id}` | Admin | Update an event |
| DELETE | `/api/events/{id}` | Admin | Delete an event |
| POST | `/api/events/{id}/add-seats` | Admin | Increase seat inventory |
| POST | `/api/events/{id}/book` | User | Book tickets |
| GET | `/api/bookings/me` | User | List your bookings |
| POST | `/api/bookings/{id}/cancel` | User | Cancel a booking and restore seats |

Errors use a uniform envelope:

```json
{ "error": { "code": "VALIDATION_ERROR", "message": "..." } }
```

## Testing

```powershell
cd backend
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

The suite covers authentication, event CRUD, search, seat additions, booking,
cancellation, the error envelope, CORS, the admin seed script, and concurrent
oversell protection.

## Design notes

- **Money** is stored and transported as integer **paise**; the UI formats it as ₹.
- **Time** is UTC throughout, with an injectable `Clock` for deterministic tests.
- **No overselling:** seat counts change through a single guarded
  `UPDATE ... WHERE seats_available >= :n`, so concurrent bookings cannot
  drive inventory negative. Cancellation restores seats atomically.
- **Layering:** routers handle HTTP, services hold rules, repositories own
  queries, models describe storage.
- **Consistency:** all validation/domain errors share one envelope; validation
  failures map to `422 VALIDATION_ERROR`.
