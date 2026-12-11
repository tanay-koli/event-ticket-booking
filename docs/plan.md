# Event Ticket Booking System: Design and Implementation Plan

A design document and step-by-step build plan for the Incubyte TDD kata, with ready-to-paste prompts for the AI model that will do the building.

**Status:** Draft for approval. Nothing is built until this is approved.

## 1. Intent

Build a full-stack Event Ticket Booking System (FastAPI backend, React frontend) that satisfies the kata spec exactly, and that shows a clean Red-Green-Refactor history, honest AI attribution and a polished, creative UI. The grader mostly reads process: commit history, tests, README and the AI usage trail. The code has to work, but the evidence of how it was built matters as much.

## 2. Goals, non-goals, anti-goals

**Goals**

- Every endpoint, field and business rule in the spec works as written, with clear errors.
- Backend logic is built test-first, with visible red, green and refactor commits.
- The UI is light-themed, responsive and distinctive (lavender palette, big typography, seat-map visual).
- The author can explain any line of the code in the interview.

**Non-goals**

- Real per-seat selection, ticket classes, booking fees or tax (the spec is count-based).
- Payments, emails, QR codes.
- Multi-tenant or multi-currency support.

**Anti-goals (a failure even if everything works)**

- Any deviation from the spec API contract.
- A reused or copied repository, edited or summarised AI history, or missing co-author trailers.
- Overselling seats under concurrent bookings.
- Code the author cannot explain.

## 2A. Spec conformance matrix (PDF -> plan)

Every requirement in the assessment PDF is mapped to the plan section that satisfies it. The last column flags anything the plan adds beyond the spec, so the additions are clearly deliberate and not mistaken for drift.

| PDF requirement | Where covered | Adds beyond spec? |
| --- | --- | --- |
| Token-based auth: register and login | §7, B2 | JWT + hashed password (chosen), error envelope |
| POST /api/events (admin) | §7, B3 | 409 error shape |
| GET /api/events (upcoming) | §7, B3 | Requires a token (PDF: "Protected") |
| GET /api/events/search | §7, B4 | Requires a token; 422 on invalid ranges |
| PUT /api/events/:id (admin) | §7, B3 | Never changes seats |
| DELETE /api/events/:id (admin) | §7, B3 | 409 when confirmed bookings exist |
| POST /api/events/:id/book | §7, B6 | Atomic guarded UPDATE; paise snapshot |
| POST /api/events/:id/add-seats (admin) | §7, B5 | Raises total_seats as well |
| GET /api/bookings/me | §7, B7 | Newest-first with event summary |
| POST /api/bookings/:id/cancel | §7, B7 | Guarded status update before seat restore |
| Event fields (id, code, name, venue, category, date/time, price, seats) | §6 | total_seats + seats_available split |
| Unique event code on create and update | §8.1 | - |
| Ticket count: whole, >= 1, <= available, seats unchanged on reject | §8.2 | - |
| No past events | §8.3 | Clock injection for testability |
| Booking record: user, event, tickets, price-at-booking total, time, status | §8.4, §6 | unit_price + total_price columns |
| Cancellation: owner only, before start, no double cancel, seats returned | §8.6 | - |
| Frontend stack: HTML5, CSS3, Tailwind, React, SPA | §9, F0 | Vite |
| Register and login forms | F1 | - |
| Homepage listing upcoming events | F2 | - |
| Search and filter events | F2 | - |
| Book button disabled when sold out or started | F3 | Seat-map visual |
| My Bookings with Cancel when still allowed | F4 | - |
| Admin forms: add, update, delete, add seats | F4 | - |
| Visually appealing, responsive, great UX | §9 | Design tokens, seat visuals |
| TDD: visible Red-Green-Refactor in commits | §11 | - |
| Clean code, SOLID, comments and naming | §5, Prompt 0 | - |
| Git: frequent, descriptive commits | §11 | - |
| AI co-author trailer on every AI-assisted commit | §12 | - |
| README "My AI Usage" section | §12, D1 | - |
| prompts/ folder: unedited history of every session | §12, D2 | - |
| README setup, screenshots, test report | D1 | - |
| Deliverable: public repo link or git bundle | D2 | - |
| Fresh repo, first commit after receipt | §3 | - |
| Original work, no copied repos | §2 anti-goals | - |
| Optional live deployment (brownie points) | D3 | - |

## 3. Constraints

- Backend must be Node/TypeScript, Python with Django or FastAPI, or Ruby on Rails. **FastAPI chosen** (Flask is not on the list).
- A real database is required; in-memory is not enough.
- Frontend: HTML5, CSS3, Tailwind, React.
- New repository whose first commit is dated after the assessment was received.
- `prompts/` must hold unedited AI histories of every session (redacting secrets and local paths only).

## 4. Approaches considered

| Decision | Options | Chosen | Why |
| --- | --- | --- | --- |
| Backend framework | Flask, Django, FastAPI | **FastAPI** | Flask not allowed; Django heavier; FastAPI is minimal, validates with Pydantic and gives free API docs. |
| Database | SQLite only; PostgreSQL only; SQLite locally and PostgreSQL in production | **Both, via `DATABASE_URL`** | Easy local setup for reviewers plus a deployable production path. |
| Seating | None; presentational seat visual; real seat picking | **Presentational visual** | Keeps the API spec-compliant while borrowing the look of the inspiration images. |

The user picked each of these in discussion.

## 5. Architecture and decisions

**Stack:** FastAPI, SQLAlchemy 2.0, Alembic, pytest, pytest-cov, PyJWT, bcrypt (via passlib or the bcrypt package). Frontend: React, Vite, Tailwind CSS, React Router, Vitest with React Testing Library.

**Layers:** routers (HTTP only) → services (business rules) → repositories (SQLAlchemy queries). Rules never live in routers. Services receive a `Clock` dependency so time-based rules are testable.

**Decisions made by the assistant (proposals, open to change):**

- Prices are stored as integers in paise; totals are computed server-side and snapshotted on the booking.
- All timestamps are stored in UTC and sent as ISO 8601.
- Registration always creates a normal user. The first admin comes from an env-driven seed script (`ADMIN_EMAIL`, `ADMIN_PASSWORD`).
- JWT access token with a role claim; `get_current_user` and `require_admin` are reusable dependencies.
- Every endpoint except register and login requires a token. The PDF labels the whole Events group "Protected", so `GET /events` and `GET /events/search` need a token just like the write routes; the landing page stays public and the event list is shown after login.
- Deleting an event that has confirmed bookings is rejected with 409 (protects booking records). Events with no confirmed bookings can be deleted.
- `PUT /api/events/:id` never changes seats. Seats change only through `add-seats`, booking and cancelling.
- Categories are a fixed enum: `concert`, `conference`, `sports`, `theatre` (the PDF lists these as examples; the plan fixes them so search filters and the UI can rely on a closed set).

**Deliberate additions beyond the spec (documented so they are not read as drift):**

- One error shape everywhere: `{ "error": { "code": "...", "message": "..." } }`. The PDF asks only for "a clear error".
- `DELETE /events/:id` returns 409 when confirmed bookings exist; the PDF does not say what to do here, and refusing protects booking records.
- `PUT /events/:id` never changes seats; seats move only through `add-seats`, booking and cancelling.
- `add-seats` raises `total_seats` and `seats_available` together so `seats_available <= total_seats` always holds.
- Prices stored as integer paise; all timestamps stored UTC and sent as ISO 8601.
- Fixed category enum (above), chosen over free text.
- All event routes require authentication, per the PDF's "Protected" label.

## 6. Data model

**users:** id, email (unique), name, password\_hash, role (`user` or `admin`), created\_at.

**events:** id, code (unique), name, venue, category, starts\_at (UTC), ticket\_price (integer paise), total\_seats, seats\_available, created\_at. Check constraints: `seats_available >= 0` and `seats_available <= total_seats`.

**bookings:** id, user\_id, event\_id, tickets, unit\_price (paise at booking time), total\_price (paise), booked\_at, status (`confirmed` or `cancelled`), cancelled\_at (nullable).

## 7. API contract

All routes are under `/api`. Errors use one shape: `{ "error": { "code": "EVENT_CODE_TAKEN", "message": "..." } }`.

| Method and path | Access | Notes |
| --- | --- | --- |
| POST /auth/register | public | name, email, password; returns user |
| POST /auth/login | public | returns `access_token` and user |
| POST /events | admin | create; 409 on duplicate code |
| GET /events | user | upcoming only, soonest first |
| GET /events/search | user | optional `q`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`; all combinable |
| PUT /events/{id} | admin | partial or full update; 409 on duplicate code |
| DELETE /events/{id} | admin | 409 if confirmed bookings exist |
| POST /events/{id}/book | user | `{ "tickets": n }` |
| POST /events/{id}/add-seats | admin | `{ "seats": n }`, n at least 1 |
| GET /bookings/me | user | newest first, includes event summary |
| POST /bookings/{id}/cancel | owner | see rules below |

Route order matters: declare `/events/search` before `/events/{id}`.

**Status codes:** 201 created, 200 OK, 401 missing or invalid token, 403 wrong role or not the owner, 404 not found, 409 business-rule conflict (duplicate code, not enough seats, sold out, event started, already cancelled, event has bookings), 422 invalid input (including a ticket count that is not a whole number or is below 1).

## 8. Business rules to turn into tests

1. Event code must be unique on create and on update (updating an event to keep its own code is fine).
2. Tickets must be a whole number, at least 1 and no more than the seats available; otherwise reject and leave seats unchanged. Reject `0`, negatives, `1.5`, strings and `null`.
3. An event whose start time has passed cannot be booked.
4. A successful booking stores user, event, tickets, unit price, total price (unit price times tickets), booking time and status `confirmed`, and decreases seats by that amount.
5. Changing an event price later does not change existing bookings.
6. Only the booking owner can cancel, and only before the event starts. Cancelling sets status `cancelled`, records `cancelled_at`, and returns the tickets to seats available. A second cancel is rejected and seats do not change again.
7. Admin-only endpoints return 403 for normal users and 401 without a token.
8. Seats cannot go below zero or above total through any path.
9. **Concurrency:** booking uses one atomic statement, `UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n AND starts_at > :now`, checked by affected row count, in the same transaction as the booking insert. Cancelling uses a guarded status update before restoring seats. A test fires many parallel bookings for a small number of seats and asserts no overselling.

## 9. Frontend design

**Look:** light theme inspired by FilmTIX (lavender, near-black buttons, soft cards), the EventEase homepage structure, and the oversized typography of Voice Stage.

**Tokens:** background `#F6F5FA`, surface `#FFFFFF`, lavender `#D9D3F2` and `#8E83D8`, ink `#15141A`, muted `#6B6878`, success `#2E9E6B`, danger `#D64550`. Display font a high-contrast serif (for example Fraunces), body font DM Sans. Large rounded corners, subtle shadows.

**Pages**

- **Home:** oversized headline on a lavender wash, countdown to the next event, featured carousel, category tiles. Logged-out visitors see calls to action for login and register.
- **Events:** date strip, search box, filters for category, venue, date range and price, cards with a Book button.
- **Booking panel (modal or detail page):** seat visual, ticket stepper, live total, Book button. The button is disabled with a visible reason when sold out or started.
- **My Bookings:** ticket-shaped cards with status badge and a Cancel button only when cancelling is still allowed.
- **Admin:** stats panel (total, sold, available), forms to add, edit and delete events, and add seats.
- **Login and Register.**

**Seat visual (presentational only):** SVG components chosen by category: theatre grid, stadium bowl (sports and concerts), block layout (conferences). Sold seats are filled by the sold ratio using a deterministic pattern seeded by event id, so the picture does not shuffle on re-render. The seats being selected light up as the stepper changes.

**Images:** category gradients and icons, no photos.

**Responsive:** mobile-first; on phones the booking summary is pinned to the bottom.

**Frontend structure:** `src/api` (fetch wrapper with token and error mapping), `src/context` (auth), `src/pages`, `src/components`, `src/components/seatmaps`. Token kept in localStorage; a 401 clears it and redirects to login.

## 10. Repository layout

```
ticket-booking/
  backend/
    app/ (main.py, config.py, database.py, models/, schemas/, routers/, services/, repositories/, security.py, clock.py, errors.py)
    alembic/
    tests/ (unit/, api/, conftest.py)
    scripts/seed_admin.py
    requirements.txt
  frontend/ (Vite app)
  prompts/            raw AI histories, unedited
  docs/ (this design doc, screenshots, test report)
  README.md
```

## 11. Implementation plan

Every step is a test commit (red), then an implementation commit (green), then an optional refactor commit. Commit messages follow `test:`, `feat:`, `refactor:`, `docs:`, `chore:`. Any commit where an AI tool helped ends with two blank lines and the co-author trailer from the spec.

**Backend**

- **B0 Setup:** repository, virtualenv, pytest, health check test, SQLAlchemy session, test fixtures using a temporary SQLite file (not in-memory).
- **B1 Models and migrations:** models, Alembic initial migration, constraint tests.
- **B2 Auth:** register (duplicate email rejected, password hashed), login, JWT, `get_current_user`, `require_admin`.
- **B3 Events:** create (admin, unique code), list upcoming, update, delete, validation.
- **B4 Search:** each filter alone, then combinations, empty results.
- **B5 Add seats:** admin only, positive whole numbers only, raises total and available.
- **B6 Booking:** all rules in section 8 items 2 to 5 and 8 to 9.
- **B7 My bookings and cancel:** ownership, timing, double cancel, seat restoration.
- **B8 Hardening:** concurrency test, unified error handler, seed script, CORS, coverage report (target 90 percent or more on services and routers).

**Frontend**

- **F0 Setup:** Vite, Tailwind, router, design tokens, API client.
- **F1 Auth:** register and login forms, auth context, protected routes.
- **F2 Events:** home, listing, search and filters, date strip.
- **F3 Booking:** seat visuals, stepper, disabled states, total.
- **F4 My Bookings and Admin:** cancel flow, admin forms and stats.
- **F5 Polish:** responsive pass, loading and error states, empty states, accessibility basics, a few component tests with Vitest.

**Delivery**

- **D1:** README (overview, setup for backend and frontend, screenshots, test report, **My AI Usage**), coverage and test output saved in `docs/`.
- **D2:** `prompts/` folder complete; `git bundle` verified or public repository link.
- **D3 (optional):** deploy backend and PostgreSQL (for example Render or Railway) and frontend (for example Vercel or Netlify).

**Submission checklist (PDF deliverables, all mandatory unless marked):**

- [ ] README explains the project and gives exact local setup/run steps for backend and frontend.
- [ ] Screenshots of the running app are included and stored in `docs/`.
- [ ] Test report / test-suite output is saved in `docs/`.
- [ ] "My AI Usage" section lists every tool, how it was used and a reflection.
- [ ] `prompts/` holds an unedited export of **every** AI session, including a raw copy of this Claude design conversation, named by tool.
- [ ] Every AI-assisted commit ends with the two-blank-line + co-author trailer.
- [ ] Fresh repository; first commit is dated after the assessment was received.
- [ ] Submission method chosen and prepared: **public repo link** or **`git bundle`** (run `git bundle verify` and confirm it reports "okay").
- [ ] (Optional, brownie points) live deployment link added to README.

## 11A. Risks and mitigations

- **Overselling under concurrent bookings** -> one atomic guarded `UPDATE ... WHERE seats_available >= :n AND starts_at > :now`, rowcount checked in the same transaction as the insert, plus a parallel-bookings test (B8).
- **Time-based rules hard to test** -> inject a `Clock`; never call `datetime.utcnow()` directly in services.
- **Low coverage on the rules that matter** -> target 90 percent or more on `services/` and `routers/`; save the report in `docs/`.
- **AI history treated as edited** -> export histories as-is, redact only secrets, personal data and local paths, and never summarise or reformat.
- **Accidental spec drift** -> every API change is checked against §2A and raised before coding; the error shape and extra rules are documented in §5.
- **Duplicate event code races** -> rely on a unique DB constraint and map the integrity error to 409, not just a pre-check.

## 12. AI history and attribution (mandatory)

- Every AI session used on this assessment goes into `prompts/`, exactly as exported. **This brainstorming conversation with Claude counts as a session**: add a share link or a complete pasted copy, named by tool. Save this exact design/planning transcript unedited as its own file in `prompts/` before submitting.
- Do not summarise or tidy histories. Redact only credentials, personal data and local paths.
- Keep a small private log of which tool was used for which commit so trailers are accurate.
- The README section "My AI Usage" lists the tools, how each was used (design brainstorming with Claude; code and tests with the other model), and an honest reflection.
- Trailer format at the end of a commit message:

```
feat: implement booking service

Generated initial service with an AI assistant, then reviewed and adjusted
the atomic seat update by hand.


Co-authored-by: AI Tool Name <AI@users.noreply.github.com>
```

## 13. Left to the builder

Exact Pydantic schema names, folder file names inside each layer, pagination (not required; skip unless the list grows), and exact Tailwind class choices. Any choice that changes the API contract must be raised, not decided silently.

## 14. Prompts for the building model

Paste **Prompt 0** at the start of every session, then paste one phase prompt at a time. Review the diff and run the tests yourself before committing. Do not edit these prompts after use, because they become part of your history.

### Prompt 0: standing rules (paste first, every session)

```
You are helping me build an Event Ticket Booking System for a TDD kata. Follow these rules in every reply.

Stack: FastAPI, SQLAlchemy 2.0, Alembic, pytest, pytest-cov, PyJWT, bcrypt. SQLite for local dev and tests (use a temporary file, never in-memory), PostgreSQL in production via DATABASE_URL. Frontend: React, Vite, Tailwind CSS, React Router, Vitest.

Architecture: routers (HTTP only) -> services (all business rules) -> repositories (queries). Inject a Clock so time rules are testable. Prices are integer paise. Timestamps are UTC. Errors always use {"error": {"code": "...", "message": "..."}}.

Process: strict Red-Green-Refactor. Write failing tests first and STOP so I can commit them as a test: commit. Then implement the minimum to pass and STOP for a feat: commit. Then propose refactors separately. Never write implementation before I confirm the failing tests were committed. Do not touch the API contract in the design doc without asking.

Code quality: SOLID, clear names, docstrings and comments that explain why, no dead code. After each step, list the files you changed and the command to run the tests.

I will paste the design doc sections you need. If anything is ambiguous, ask one question before coding.
```

### B0 to B1: setup, models, migrations

```
Step B0-B1. Create the backend skeleton in backend/ per the repository layout: app factory, config (DATABASE_URL, JWT secret, JWT expiry), database session, a Clock class, and a /api/health route. First write the failing health test and the conftest fixtures (temporary SQLite file, fresh schema per test, TestClient, a dependency override for the Clock). Stop after the failing tests.
Then, after I confirm, implement. Next write failing tests for the models and constraints: unique user email, unique event code, seats_available >= 0 and <= total_seats, booking status values. Then implement the models and the Alembic initial migration.
```

### B2: authentication

```
Step B2. Spec: POST /api/auth/register (name, email, password) creates a normal user only; duplicate email -> 409; password stored hashed. POST /api/auth/login returns access_token and user. Add get_current_user and require_admin dependencies (401 without or with a bad token, 403 for a non-admin). Write failing tests first for: success, duplicate email, weak or missing fields (422), wrong password, expired token, tampered token, admin vs user access. Stop after the failing tests.
```

### B3 to B5: events, search, add seats

```
Step B3. Events per the design doc section 7 and 8. Write failing tests for: admin creates an event (201); normal user gets 403; duplicate code -> 409 with a clear error on both create and update (updating an event while keeping its own code is allowed); GET /api/events returns only upcoming events, soonest first; PUT updates fields but never seats; DELETE returns 409 if confirmed bookings exist, otherwise 200. Stop after the failing tests, then implement.

Step B4. GET /api/events/search with optional q (name, case-insensitive partial), venue, category, date_from, date_to, min_price, max_price, all combinable; declare the route before /events/{id}. Test each filter alone, combinations, invalid ranges (422) and empty results.

Step B5. POST /api/events/{id}/add-seats with {"seats": n}: admin only, n must be a whole number >= 1, increases both seats_available and total_seats. Test invalid input and non-admin access.
```

### B6: booking

```
Step B6. POST /api/events/{id}/book with {"tickets": n}. Rules: n is a whole number >= 1 and <= seats_available; reject 0, negatives, 1.5, strings and null with a clear error and leave seats unchanged; reject events whose start time has passed; store a booking with user, event, tickets, unit_price, total_price = unit_price * tickets, booked_at and status confirmed; decrease seats by n. Implement the seat decrement as ONE atomic statement: UPDATE events SET seats_available = seats_available - :n WHERE id = :id AND seats_available >= :n AND starts_at > :now, and treat rowcount 0 as a conflict, in the same transaction as the booking insert. Write the failing tests first, including a test that a later price change does not alter an existing booking. Stop after the failing tests.
```

### B7 to B8: my bookings, cancel, hardening

```
Step B7. GET /api/bookings/me (newest first, include a small event summary). POST /api/bookings/{id}/cancel: only the owner (403 otherwise), only before the event starts (409 after), a second cancel is rejected (409) and must not restore seats twice. Cancelling sets status cancelled, records cancelled_at and returns tickets to seats_available using a guarded update. Write the failing tests first.

Step B8. Add a concurrency test: many parallel booking requests for a small number of seats, assert confirmed tickets never exceed total seats and seats_available never goes negative. Add a unified exception handler, a seed script scripts/seed_admin.py reading ADMIN_EMAIL and ADMIN_PASSWORD, CORS config, and a coverage report. Report which lines are uncovered and propose tests.
```

### F0 to F2: frontend foundation and events

```
Step F0-F1. In frontend/ create a Vite + React + Tailwind app with React Router. Define design tokens in tailwind.config: background #F6F5FA, surface #FFFFFF, lavender #D9D3F2 and #8E83D8, ink #15141A, muted #6B6878, success #2E9E6B, danger #D64550; fonts Fraunces (display) and DM Sans (body). Build src/api (fetch wrapper that adds the token and maps the backend error shape), an auth context, protected routes, and responsive Login and Register pages. A 401 clears the token and redirects to login.

Step F2. Build Home (oversized headline on a lavender wash, countdown to the next event, featured carousel, category tiles) and Events (date strip, search box, filters for category, venue, date range and price, responsive card grid using category gradients and icons, no photos). Call GET /api/events and GET /api/events/search. Include loading, empty and error states.
```

### F3 to F5: booking, bookings, admin, polish

```
Step F3. Build the booking panel. Create SVG seat visuals in src/components/seatmaps: TheatreGrid, StadiumBowl and BlockLayout, chosen by category (theatre -> grid, sports and concert -> bowl, conference -> blocks). Props: total, available, selecting. Fill sold seats by the sold ratio with a deterministic pattern seeded by the event id; light up the seats being selected as the ticket stepper changes. Add a stepper (min 1, max available), a live total (tickets x price, formatted as rupees from paise) and a Book button that is disabled with a visible reason when the event is sold out or has started. This is presentational only: the request body stays {"tickets": n}.

Step F4. My Bookings page with ticket-shaped cards, a status badge, and a Cancel button only when the booking is confirmed and the event has not started. Admin page (admin role only): stats (total, sold, available), forms to add, edit and delete events, and add seats, with confirmation before delete.

Step F5. Responsive and accessibility pass (keyboard focus, labels, contrast), mobile layout with the booking summary pinned to the bottom, and Vitest tests for the stepper, the disabled Book states and the Cancel visibility rule.
```

### D1: documentation

```
Step D1. Draft README.md with: project overview, features, tech stack, backend and frontend setup (env variables, migrations, seed admin, run commands), how to run tests and coverage, a section for screenshots with placeholders, and a "My AI Usage" section skeleton listing tools, how each was used and a reflection. Do not invent facts: leave TODO markers where I must fill in real usage, screenshots and test results.
```

## 15. Approval checklist

- [x] Stack and database choices are final.
- [x] The section 5 assistant decisions are accepted or changed.
- [x] Category handled as a fixed enum (`concert`, `conference`, `sports`, `theatre`).
- [x] All event routes (including `GET /events` and `/search`) require authentication.
- [x] The API contract and error shape are accepted.
- [x] The section 5 "additions beyond the spec" are accepted.
- [x] The frontend pages and visual direction are accepted.
- [x] Prompts are ready to use as they stand.
- [ ] Spec conformance matrix (§2A) reviewed.
- [ ] Submission method decided: public repo link or `git bundle`.
- [ ] Deployment is optional; decide whether D3 is in scope.
