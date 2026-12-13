# Event Ticket Booking System

A full-stack event ticket booking system built test-first (TDD) for the
Incubyte assessment, featuring multi-tier seating, an interactive SVG venue map,
and atomic seat reservation.

- **Backend:** FastAPI, SQLAlchemy 2.0, Alembic (SQLite by default), JWT auth
- **Frontend:** React 18, Vite, Tailwind CSS

The original design and implementation plan lives in [docs/plan.md](docs/plan.md),
and the full test & build verification report is in [docs/test-report.md](docs/test-report.md).

## Features

- Email/password registration and login with bcrypt hashing and JWT bearer tokens
- Role-based access: regular users and admins (seeded via CLI scripts)
- Multi-tier ticket inventory (`GA`, `VIP`, `Fanpit`, `Lounge`, `Seated`) with per-tier pricing and live availability
- Admin event management: create, update, delete events, configure tiers, and add seat inventory
- Event browsing and search by keyword, venue, category, date range, and price
- Interactive SVG venue map and tier selector inside the booking dialog (disabled automatically when sold out or after an event has started)
- Atomic booking (`UPDATE ... WHERE seats_available >= :n`) that never oversells, even under concurrent requests
- "My bookings" listing with instant seat-restoring cancellation before showtime
- Consistent error envelope, CORS, and a health check

## Project layout

```
backend/
  app/
    routers/        HTTP endpoints (auth, events, bookings, health)
    services/       business rules and orchestration
    repositories/   database queries
    models/         SQLAlchemy models (User, Event, EventTier, Booking)
    schemas/        Pydantic request/response models
    clock.py        injectable clock (deterministic tests)
    security.py     hashing, JWT, current-user/admin dependencies
    errors.py       error envelope + exception handlers
    config.py       settings (environment / .env)
    main.py         application factory (CORS, routers)
  alembic/          database migrations (0001 initial, 0002 tiers & images)
  scripts/          seed_admin.py, seed_demo.py
  tests/            pytest suite (API, unit, concurrency)
frontend/
  public/images/    local 16:9 event cover artwork
  src/
    api/            fetch client + endpoint wrappers
    components/     NavBar, EventCard, BookingDialog, VenueMap, ProtectedRoute
    context/        AuthContext
    lib/            formatting helpers
    pages/          Home, Login, Register, Events, MyBookings, Admin
docs/
  plan.md           design and implementation plan
  test-report.md    test suite and coverage report
  screenshots/      UI screenshots referenced below
prompts/            raw AI chat history exports for all assessment sessions
```

## Screenshots

### Home Dashboard
![Home dashboard](docs/screenshots/home-dashboard.png)

### Events & Search Filters
![Events browsing and search](docs/screenshots/events-search.png)

### Ticket Tier Selector & Interactive Venue Map
![Booking dialog with ticket tiers and venue map](docs/screenshots/booking-dialog.png)

### My Bookings
![My Bookings page](docs/screenshots/my-bookings.png)

### Admin Console — Create Event & Tier Inventory
![Admin create event form](docs/screenshots/admin-create.png)
![Admin event and tier inventory](docs/screenshots/admin-inventory.png)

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
# Optional: seed rich demo users, 8 multi-tier events, and sample bookings
python -m scripts.seed_demo

uvicorn app.main:app --reload
```

- API: <http://localhost:8000>
- Interactive docs: <http://localhost:8000/docs>
- Health: `GET /api/health`

`seed_admin` creates (or promotes) an admin from `ADMIN_EMAIL` / `ADMIN_PASSWORD`
(defaults: `admin@example.com` / `admin-password`). `seed_demo` additionally seeds
demo user accounts (`demo@example.com` / `demo-password` and `riya@example.com` /
`demo-password`), 8 events across all categories with tiered seating, and sample
bookings. Override credentials for anything beyond local use.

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
| POST | `/api/events/{id}/add-seats` | Admin | Increase seat inventory (`seats`, optional `tier_id`) |
| POST | `/api/events/{id}/book` | User | Book tickets (`tickets`, optional `tier_id`) |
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

The backend suite currently has **93 passing tests** at **94% statement coverage**
(`769` statements, `44` missed), covering authentication, event CRUD, search,
multi-tier seating, seat additions, booking, cancellation, the error envelope,
CORS, seed scripts, and concurrent oversell protection. See
[docs/test-report.md](docs/test-report.md) for the full breakdown and frontend
production build output.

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

## My AI Usage

### AI Tools Used

- **opencode (DeepSeek V4.1 Flash):** Used during the initial build phase (`2026-12-11`) for architecture planning and Red-Green-Refactor implementation of the FastAPI backend and initial React frontend.
- **Antigravity (Gemini 4 Hydrogen):** Used during the enhancement and verification phase (`2026-12-13`) to add multi-tier ticket pricing, demo seed data, event cover images, the redesigned dark-mode UI with an interactive SVG venue map, test reporting, and submission readiness checks.

### How I Used Them

- **Architecture & Planning:** Drafted and refined the spec-conformance matrix, database schema, and layered architecture in [docs/plan.md](docs/plan.md) before writing application code.
- **Test-Driven Development (TDD):** Used AI to write failing `pytest` API, unit, and concurrency tests first (`test:` commits), then implemented the corresponding models, repositories, services, and routers (`feat:` commits) to make them pass.
- **Feature Extension & UI Iteration:** Generated Alembic migration `0002` and `EventTier` logic for per-tier seat inventory, built `scripts/seed_demo.py` and 16:9 event cover artwork, and iterated on React + Tailwind components (`EventCard`, `BookingDialog`, `VenueMap`, `Admin`, `MyBookings`).
- **Verification & Documentation:** Generated test/coverage summaries and audited the repository against every requirement in the assessment brief.

### Reflection on AI Impact

Using AI coding assistants accelerated repetitive scaffolding (schemas, CRUD routers, Tailwind layouts, and seed fixtures) and helped keep test coverage high by making it fast to write thorough negative/edge-case tests before implementation. At the same time, every AI-generated change required active review—especially around atomic `UPDATE` guards for concurrent bookings, timezone handling (`UTC` comparisons against past events), migration backwards-compatibility for non-tiered events, and ensuring assessment deliverables (commit history, co-author trailers, and raw chat transcripts) stayed accurate and complete.
