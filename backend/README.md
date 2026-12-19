# AirBooking backend

Django REST API for the AirBooking flight assessment. Uses SQLite by default, email based accounts, JWT authentication, Celery and Redis for approval notifications, and an optional AirLabs flight status adapter.

## Setup (Windows PowerShell)

Install Python 3.11+ first if `py` is unavailable. From this directory:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations users flights bookings
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The example email backend prints messages to the server console. Run Redis and a Celery worker in separate terminals for asynchronous email delivery:

```powershell
celery -A config worker -l info
```

Use a unique `DJANGO_SECRET_KEY`, `REDIS_URL`, `EMAIL_BACKEND`, and `DEFAULT_FROM_EMAIL` in `.env` for deployment. Production settings reject the development/example secret when `DJANGO_DEBUG=False`. Provide `AIRLABS_API_KEY` to enable the optional external status adapter; with no key or a provider failure, the service reports the stored status and marks it as non-live. Never put real credentials in source control.

## Database and admin

SQLite database is `db.sqlite3`. Generate migration files with `python manage.py makemigrations`, and apply them with `python manage.py migrate`. The Django admin is at `/admin/`. Create the first admin using `createsuperuser`; it is approved and has the `ADMIN` role.

## API

All responses use JSON. JWT access tokens are sent as `Authorization: Bearer <access>`. Pending and rejected accounts cannot obtain tokens; profile and flight endpoints also require an approved account, and refresh checks current approval state. New users default to pending approval. JWT refresh uses SimpleJWT's `refresh` field.

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Register (full_name, email, password) |
| POST | `/api/auth/login/` | Login (email, password), returns access and refresh |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/auth/profile/` | Current authenticated profile |
| GET | `/api/flights/search/` | Search flights; optional `departure_airport`, `arrival_airport`, `date` (YYYY-MM-DD), `available` |
| GET | `/api/flights/{id}/` | Flight details |
| GET | `/api/flights/{id}/status/` | External status when AirLabs is configured, with explicit stored-status fallback |
| POST / GET | `/api/bookings/` | Book (`flight_id`, `seats`) / list own bookings |
| GET | `/api/bookings/{id}/` | Retrieve own booking |
| PUT / PATCH / DELETE | `/api/bookings/{id}/` | Update own booking seat count / cancel booking and release seats |
| GET | `/api/admin/users/pending/` | Admin: pending users |
| GET | `/api/admin/users/?approval_status=PENDING\|APPROVED\|REJECTED` | Admin: user directory, optionally filtered |
| GET / PUT / PATCH / DELETE | `/api/admin/users/{id}/` | Admin: inspect, update account state, or remove account (booked users are protected) |
| POST | `/api/admin/users/{id}/approve/` | Admin: approve and queue activation email; response indicates queue success |
| POST | `/api/admin/users/{id}/reject/` | Admin: reject |
| GET / POST | `/api/admin/flights/` | Admin: list / create flights |
| GET / PUT / PATCH / DELETE | `/api/admin/flights/{id}/` | Admin: inspect, edit, or remove an unbooked flight |
| PUT | `/api/admin/flights/{id}/status/` | Admin: set status |
| GET | `/api/admin/bookings/stats/` | Admin: booking counts and paid total |

Flight creation accepts airline, flight_number, departure_airport, arrival_airport, departure_at, arrival_at, ticket_price, total_seats and status. Available seats initialize to total seats. Flight status PUT accepts `{"status":"DELAYED"}`. Booking payment is simulated as successful; bookings are confirmed and the guarded seat decrement is committed in the same database transaction. Concurrent SQLite lock errors are retried briefly, then the conditional seat update returns an availability error rather than allowing negative inventory. PostgreSQL is recommended for higher write concurrency in production.

## Admin walkthrough

1. Register a normal user; login is rejected while pending.
2. Sign in as the superuser and use the admin users endpoints to approve or reject the registration. If Redis is unavailable, approval remains saved and the response reports that the activation email was not queued.
3. With Redis and a Celery worker running, approval sends an activation email; with the default console email backend, delivery output is printed locally.
4. Log in as the approved user, search flights and submit a booking.

## Admin credentials for testing

There is no shared administrator username or password in the repository. For a local test environment, run `python manage.py createsuperuser` and enter an email and password you control. Use those credentials to log in to the application; do not deploy a development admin account or reuse its password.

## Assignment contact

YUAI Soft Solutions Pvt. Ltd. — yuaisoftsolutions@gmail.com, www.yuaisoftsolutions.com. The assignment PDF lists the office at Floor 3, Tower 2, Alfa Horizon, Room No. 3M, Vallarpadam, Kochi, Kerala 682504.

## Tests

Run `python manage.py test`. Tests cover registration and approval login states, JWT refresh and revocation, activation email task delivery through the local mail backend, CORS, protected flight filtering/status, booking ownership and seat limits, concurrent overbooking protection, admin permissions, approval/rejection, flight management and booking statistics. Redis broker delivery itself requires a running Redis server and worker.
