# Test Report — Event Ticket Booking System

## Summary

- **Backend Suite (`pytest`):** **93 passed**, 0 failed (`14.35s`)
- **Code Coverage (`pytest --cov=app`):** **94%** total statement coverage (`769` statements, `44` missed)
- **Frontend Production Build (`npm run build`):** **Passed** (`vite build`, 51 modules transformed in `1.77s`)

---

## Backend Test Suite Breakdown

Command run from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest -v --cov=app --cov-report=term-missing
```

### Results by Test File

| Test File | Cases | Result | Scope |
| --- | --- | --- | --- |
| `tests/api/test_add_seats.py` | 8 | Passed | Admin seat inventory addition, strict validation, RBAC |
| `tests/api/test_auth.py` | 15 | Passed | Registration, login, JWT tokens, duplicate email, auth errors |
| `tests/api/test_booking.py` | 12 | Passed | Ticket booking, total price calculation, seat decrement, past-event guard |
| `tests/api/test_bookings.py` | 8 | Passed | `GET /api/bookings/me`, cancellation, ownership, seat restoration |
| `tests/api/test_concurrency.py` | 1 | Passed | Parallel booking threads prevent overselling |
| `tests/api/test_events.py` | 15 | Passed | Event CRUD, admin enforcement, unique event codes |
| `tests/api/test_events_extra.py` | 4 | Passed | Additional create/update/delete branch coverage |
| `tests/api/test_hardening.py` | 4 | Passed | Error envelope consistency and CORS headers |
| `tests/api/test_health.py` | 1 | Passed | `GET /api/health` |
| `tests/api/test_search.py` | 11 | Passed | Event search by query, venue, category, date range, price range |
| `tests/api/test_tiers.py` | 6 | Passed | Multi-tier creation, duplicate tier names, per-tier booking/cancel, concurrent tier lock |
| `tests/unit/test_models.py` | 5 | Passed | ORM models, constraints, and defaults |
| `tests/unit/test_seed_admin.py` | 2 | Passed | Admin seeding idempotency & promotion |
| `tests/unit/test_seed_demo.py` | 1 | Passed | Demo users, 8 multi-tier events, images, and sample bookings seed |
| **Total** | **93** | **93 Passed** | **All backend unit, API, and concurrency tests** |

### Coverage Report

```text
Name                           Stmts   Miss  Cover   Missing
------------------------------------------------------------
app\__init__.py                    0      0   100%
app\clock.py                      18      2    89%   26, 41
app\config.py                     13      0   100%
app\database.py                   15      4    73%   34-38
app\errors.py                     25      0   100%
app\main.py                       18      0   100%
app\models\__init__.py             5      0   100%
app\models\booking.py             23      0   100%
app\models\event.py               25      0   100%
app\models\event_tier.py          20      0   100%
app\models\user.py                17      0   100%
app\repositories\__init__.py       0      0   100%
app\repositories\bookings.py      15      0   100%
app\repositories\events.py        50      4    92%   35-42
app\repositories\users.py         14      1    93%   19
app\routers\__init__.py            0      0   100%
app\routers\auth.py               16      0   100%
app\routers\bookings.py           19      0   100%
app\routers\events.py             42      1    98%   30
app\routers\health.py              6      0   100%
app\schemas\__init__.py            0      0   100%
app\schemas\booking.py            23      0   100%
app\schemas\event.py              76      0   100%
app\schemas\user.py               22      0   100%
app\security.py                   48      5    90%   31-32, 75-76, 80
app\services\__init__.py           0      0   100%
app\services\auth.py              30      3    90%   36-38
app\services\bookings.py          84     10    88%   27, 42, 45, 128, 145-146, 162-163, 177-178
app\services\events.py           145     14    90%   25, 37, 51, 119-121, 163, 182, 223-225, 240, 244-245
------------------------------------------------------------
TOTAL                            769     44    94%
```

---

## Frontend Build Check

Command run from `frontend/`:

```powershell
npm run build
```

Output:

```text
vite v5.4.21 building for production...
transforming...
✓ 51 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.74 kB │ gzip:  0.42 kB
dist/assets/index-Xa2E0Vs-.css   28.05 kB │ gzip:  5.63 kB
dist/assets/index-BdEyPqHf.js   219.40 kB │ gzip: 67.26 kB
✓ built in 1.77s
```
