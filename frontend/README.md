# AirBooking

AirBooking is a full-stack flight booking assessment project. The React client uses the Django REST API for registration, approved-user login, live flight inventory, transactional bookings, trip history, status checks, and administrator workflows. It does not include mock flight or booking records.

## Features

- Email and password registration with a pending approval state; JWT login and refresh for approved accounts.
- Flight search by airport, date, and availability, with details from backend inventory.
- Seat selection, fare review, simulated payment, backend booking confirmation, My Trips, and booking cancellation with seat release.
- Stored or AirLabs flight status, labeled so a stored fallback is not presented as live.
- Admin registration review, flight creation/editing/status, and booking statistics.
- Responsive layouts for home, account, traveller, and admin pages.

## Technology and structure

- Backend: Python, Django 5.2, Django REST Framework, Simple JWT, SQLite, Celery, Redis, CORS headers, python-dotenv.
- Frontend: React 18, Vite 6, Tailwind CSS 3, React Router 7, Axios, Lucide React.

```text
airbooking.backend/
  config/                 Settings, root URLs, WSGI/ASGI, Celery app
  users/                  Email user, approval workflow, permissions, mail task
  flights/                Flight model, APIs, status provider, admin
  bookings/               Booking model, atomic reservation, stats
airbooking.frontend/
  src/components/         Shared forms, buttons, layouts, navigation
  src/context/            User session and auth state
  src/pages/auth/         Login, registration, approval screens
  src/pages/user/         Search, booking, trips, status, profile
  src/pages/admin/        Review, flight management, reports
  src/services/           Axios client and endpoint functions
  src/routes/             Role-protected route wrapper
```

The backend setup is also documented in [airbooking.backend/README.md](../airbooking.backend/README.md).

## Assignment contact

YUAI Soft Solutions Pvt. Ltd. — [yuaisoftsolutions@gmail.com](mailto:yuaisoftsolutions@gmail.com), [yuaisoftsolutions.com](https://www.yuaisoftsolutions.com/). The assignment PDF lists the office at Floor 3, Tower 2, Alfa Horizon, Room No. 3M, Vallarpadam, Kochi, Kerala 682504.

## Admin credentials for testing

No shared administrator username or password is stored in the repository. For local testing, create an administrator with `python manage.py createsuperuser` in the backend directory and use the email and password entered in that command. This avoids shipping a reusable privileged credential.

## Requirements

- Python 3.11 or newer.
- Node.js 20 or newer and npm.
- Redis for Celery activation-email delivery. The default email backend prints mail to the Django console.
- Optional AirLabs API key for external flight-status data.

## Configure and run

### Backend

In one PowerShell terminal:

```powershell
cd D:\airbooking.backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set a unique `DJANGO_SECRET_KEY` in `.env`. The development example uses `DJANGO_DEBUG=True`; use `False` and a real secret outside local development. Add `http://localhost:5173` or `http://127.0.0.1:5173` to `CORS_ALLOWED_ORIGINS` if the frontend uses a different host. For live flight status, set `AIRLABS_API_KEY`.

Then apply the database migrations and create the first administrator:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

SQLite is the initial database at `airbooking.backend/db.sqlite3`. Apply future migrations with `python manage.py migrate`; generate model migrations with `python manage.py makemigrations`.

### Redis and Celery

Run a Redis server using the `REDIS_URL` in `.env`. In another PowerShell terminal, activate the same virtual environment and start a worker:

```powershell
cd D:\airbooking.backend
.\.venv\Scripts\Activate.ps1
celery -A config worker -l info
```

Without Redis and the worker, approval emails cannot be delivered. AirLabs credentials are optional; without them the status API returns the stored flight status with `source: "stored"` and `live: false`.

### Frontend

In a separate terminal:

```powershell
cd D:\airbooking.frontend
Copy-Item .env.example .env
npm install
npm run dev
```

`VITE_API_BASE_URL` defaults to `http://127.0.0.1:8000`. Set it in `.env` if Django runs elsewhere. Vite normally serves the app at `http://localhost:5173`.

## API endpoints

JWT-protected routes use `Authorization: Bearer <access>`. Login fields are `email` and `password`; registration fields are `full_name`, `email`, and `password`. Django REST Framework list endpoints are paginated, and the frontend reads all result pages.

| Method | Endpoint | Access / purpose |
|---|---|---|
| POST | `/api/auth/register/` | Public registration; new user is pending |
| POST | `/api/auth/login/` | Public login; returns access and refresh tokens |
| POST | `/api/auth/token/refresh/` | Refresh token; account must remain approved |
| GET | `/api/auth/profile/` | Approved authenticated profile |
| GET | `/api/flights/search/` | Approved user; optional `departure_airport`, `arrival_airport`, `date`, `available` |
| GET | `/api/flights/{id}/` | Approved user; flight detail |
| GET | `/api/flights/{id}/status/` | Approved user; external status or labeled stored fallback |
| POST | `/api/bookings/` | Approved user; body `flight_id`, `seats` |
| GET | `/api/bookings/` | Approved user; own bookings |
| GET / PUT / PATCH / DELETE | `/api/bookings/{id}/` | Approved user; own booking only; update seats or cancel and release inventory |
| GET | `/api/admin/users/pending/` | Admin; pending registrations |
| GET | `/api/admin/users/?approval_status=PENDING\|APPROVED\|REJECTED` | Admin; user directory filtered by approval state |
| GET / PUT / PATCH / DELETE | `/api/admin/users/{id}/` | Admin; inspect/change account state or delete unbooked accounts |
| POST | `/api/admin/users/{id}/approve/` | Admin; approve and queue activation email; response reports queue state |
| POST | `/api/admin/users/{id}/reject/` | Admin; reject registration |
| GET / POST | `/api/admin/flights/` | Admin; list or create flights |
| GET / PUT / PATCH / DELETE | `/api/admin/flights/{id}/` | Admin; inspect/edit flights or delete unbooked flights |
| PUT | `/api/admin/flights/{id}/status/` | Admin; update status |
| GET | `/api/admin/bookings/stats/` | Admin; booking counts and paid value |

The required task endpoints retain their paths and methods. The admin user directory uses the additional backend list and account-state endpoints documented above; the dedicated pending, approve, and reject endpoints remain in place. Django admin remains available at `/admin/` as well.

## Testing and checks

Backend:

```powershell
cd D:\airbooking.backend
.\.venv\Scripts\Activate.ps1
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Frontend:

```powershell
cd D:\airbooking.frontend
npm run build
npm audit
```

The backend tests cover registration and approval states, email task behavior, JWT refresh revocation, CORS, flight filtering/status, booking ownership and seat limits, admin permissions, simultaneous booking attempts, user administration, and statistics. The frontend has a production-build check; visual browser and full live API journey testing require a running browser and backend service.

## Known integration limits

- Live AirLabs data requires a key; real email delivery requires Redis, a Celery worker, and an email backend configuration.
- The payment step is simulated. It creates no real charge; the backend confirms the booking after its booking endpoint succeeds.
- There is no shared demo administrator credential. Create one locally with `createsuperuser`; submission reviewers need credentials provided through an appropriate private channel if they need access to a running deployment.
