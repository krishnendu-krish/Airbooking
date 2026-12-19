# AirBooking

AirBooking is a full-stack flight booking application with a Django REST Framework API and a React single-page client. It demonstrates account approval, JWT authentication, flight search, transactional seat reservations, simulated payment, trip management, flight status reporting, and administrator workflows.

## Features

- Email-based registration with administrator approval and JWT login/refresh.
- Flight search by departure airport, arrival airport, date, and seat availability.
- Flight details, seat selection, fare calculation, simulated payment, and booking confirmation.
- My Trips, booking details, cancellation, and seat inventory restoration.
- Admin dashboard for pending registrations, account management, flights, statuses, and booking statistics.
- AirLabs flight-status integration when configured, with a clearly labeled stored-status fallback.
- Celery activation-email task support.

## Technology

- **Backend:** Python 3.11+, Django, Django REST Framework, Simple JWT, SQLite, Celery, Redis, django-cors-headers, python-dotenv.
- **Frontend:** Node.js 20+, React 18, Vite, React Router, Axios, Tailwind CSS, Lucide React.

## Repository layout

```text
Airbooking/
├── backend/                 Django project and API
│   ├── config/
│   ├── users/
│   ├── flights/
│   ├── bookings/
│   ├── requirements.txt
│   └── manage.py
├── frontend/                React/Vite application
│   ├── src/
│   ├── package.json
│   └── package-lock.json
├── .gitignore
└── README.md
```

## Setup

Open two terminals from the repository root.

### 1. Configure and run the backend

Create and activate a virtual environment, install dependencies, configure the environment, apply migrations, and create an administrator account:

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`. The default email backend writes messages to the Django console. New registrations are pending until approved by an administrator.

### 2. Configure and run the frontend

In a second terminal, from the repository root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Vite prints the frontend URL, usually `http://localhost:5173/`. The frontend's `VITE_API_BASE_URL` defaults to `http://127.0.0.1:8000`.

## Environment configuration

`backend/.env.example` and `frontend/.env.example` are safe configuration templates. Copy each to `.env` locally and set values for your environment. Never commit `.env` files, production secrets, passwords, API credentials, or tokens.

Backend settings include:

- `DJANGO_SECRET_KEY`: use a unique, long random value outside local development.
- `DJANGO_DEBUG` and `DJANGO_ALLOWED_HOSTS`: set appropriately for the environment.
- `CORS_ALLOWED_ORIGINS`: include the frontend origin when it differs from the defaults.
- `REDIS_URL`, `EMAIL_BACKEND`, and `DEFAULT_FROM_EMAIL`: configure Celery and email delivery.
- `AIRLABS_API_KEY`: optional; enables provider-backed flight status.

Redis and a Celery worker are needed for asynchronous activation-email delivery. Start a worker from `backend/` with:

```powershell
celery -A config worker -l info
```

The payment flow is simulated and does not charge a real payment method. Without a configured AirLabs key, status responses use stored flight status and identify it as a fallback.

## Tests and production build

Backend checks from `backend/`:

```powershell
python manage.py check
python manage.py test
```

Frontend build from `frontend/`:

```powershell
npm run build
```

The frontend requirement audit is in [`frontend/AIRBOOKING_REQUIREMENT_VERIFICATION.md`](frontend/AIRBOOKING_REQUIREMENT_VERIFICATION.md).

## API overview

The API is rooted at `/api/`. Main routes include authentication (`/api/auth/`), flight search and details (`/api/flights/`), bookings (`/api/bookings/`), and administrator management (`/api/admin/`). See the endpoint tables in [`backend/README.md`](backend/README.md) for methods, request fields, and access requirements.

## Security and generated files

The root `.gitignore` excludes local environment files, databases, virtual environments, Python caches, Node dependencies, build output, and editor/OS artifacts. Keep the supplied `.env.example` templates, but put all real credentials in local environment files or a secret manager.
