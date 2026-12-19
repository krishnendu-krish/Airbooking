# AirBooking requirement verification against the YUAI assignment PDF

## Audit method

Source of truth: `AirBooking technical.pdf` (YUAI Soft Solutions Pvt. Ltd., 9 pages). All nine pages were extracted and rendered, then visually reviewed. Requirements below quote the PDF's wording where practical; endpoint paths and methods are transcribed as specified. The source PDF is at `C:\Users\Hp\Pictures\AirBooking technical.pdf` and is not copied into the project.

`PASS` means there is direct source or executed-test evidence. `FAIL` means the requirement is only partly met or cannot be verified to the requested standard. `NOT IMPLEMENTED` means the feature/process is absent. API-file paths are relative to `D:\airbooking.backend`; frontend paths are relative to `D:\airbooking.frontend`. `—` means the requirement has no corresponding implementation layer.

## Page-by-page requirement mapping

| PDF page | Exact requirement | Backend implementation file | Frontend implementation file | Verification evidence | Status |
|---:|---|---|---|---|---|
| 1 | “Build a functional flight booking platform” using “Django/DRF for the backend and React for the frontend.” | `config/`, `users/`, `flights/`, `bookings/` | `src/`, `package.json` | Django project and React/Vite app present; backend API tests and frontend production build pass. | PASS |
| 1 | Core proposition: “Streamlined user registration with admin approval.” | `users/models.py`, `users/serializers.py`, `users/views.py` | `src/pages/auth/AuthPages.jsx`, `src/pages/admin/AdminPages.jsx` | Registration persists PENDING; approval endpoint changes state; tests exercise pending, approval, and login flow. | PASS |
| 1 | “Efficient flight search and booking system.” | `flights/views.py`, `bookings/views.py` | `src/pages/user/TravelPages.jsx` | Filtered search and atomic seat reservation are covered by API tests; frontend build passes. | PASS |
| 1 | “Real-time flight status management.” | `flights/services.py`, `flights/views.py` | `src/pages/user/TravelPages.jsx` | API distinguishes provider result from stored fallback (`live`/`source`); fallback test passes. Provider-backed runtime was not available. | FAIL |
| 1 | “Secure authentication and data handling.” | `users/`, `config/settings.py`, `config/urls.py` | `src/context/AuthContext.jsx`, `src/services/api.js`, `src/routes/ProtectedRoute.jsx` | SimpleJWT, password hashing, account-state checks, access controls and ownership filters exist; auth/permission tests pass. | PASS |
| 1 | “Custom User model with approval_status.” | `users/models.py` | `src/pages/auth/AuthPages.jsx`, `src/pages/admin/UserManagementPage.jsx` | `AUTH_USER_MODEL` points to custom email-based model with `approval_status` choices PENDING/APPROVED/REJECTED; migrations and tests pass. | PASS |
| 1 | “JWT-based authentication.” | `config/settings.py`, `users/serializers.py`, `users/views.py` | `src/services/api.js`, `src/context/AuthContext.jsx` | SimpleJWT is configured; login returns access/refresh; refresh and rejected/inactive account behavior tested. | PASS |
| 2 | “Models for Flight and Booking with proper relationships.” | `flights/models.py`, `bookings/models.py`, `users/models.py` | `src/pages/user/TravelPages.jsx` | Booking foreign keys point to configured user and Flight; migrations/model tests pass. | PASS |
| 2 | “RESTful API endpoints for CRUD operations.” | `config/urls.py`, `users/views.py`, `flights/views.py`, `bookings/views.py` | `src/services/api.js` | Create/list/retrieve/update/delete operations exist across the user (registration/admin), flight and booking resources. Tests verify booking inventory on update/delete, and protected deletion for booked users/flights. | PASS |
| 2 | “User: extended with approval_status.” | `users/models.py`, `users/migrations/` | `src/pages/auth/AuthPages.jsx`, `src/pages/admin/UserManagementPage.jsx` | Field and choices confirmed in model and applied migration; workflow tests pass. | PASS |
| 2 | “Flight: includes flight details, pricing, and availability.” | `flights/models.py`, `flights/serializers.py` | `src/pages/user/TravelPages.jsx`, `src/pages/admin/AdminPages.jsx` | Model contains airline/number/route/times/price/total and available seats/status; serializer and UI use these fields. Flight API tests pass. | PASS |
| 2 | “Booking: user-flight relationship and payment status.” | `bookings/models.py`, `bookings/serializers.py` | `src/pages/user/TravelPages.jsx` | Booking has protected user/flight FKs and payment status; booking test confirms PAID simulation and fare total. | PASS |
| 2 | “User registration and login interfaces”; “User / admin dashboard.” | `users/views.py` | `src/pages/auth/AuthPages.jsx`, `src/pages/user/TravelPages.jsx`, `src/pages/admin/AdminPages.jsx` | Components and routes exist; production build passes. | PASS |
| 2 | “Flight search with filtering capabilities.” | `flights/views.py` | `src/pages/user/TravelPages.jsx` | API filters departure/arrival airport, date and availability; API test exercises combined filters and UI builds. | PASS |
| 2 | “Booking creation and management”; “My Trips” section. | `bookings/views.py` | `src/pages/user/TravelPages.jsx`, `src/services/api.js` | Create/list/detail and seat update/cancel APIs exist; My Trips detail exposes cancellation for confirmed bookings and returns seats to inventory. | PASS |
| 2 | “Real-time flight status display (AirLabs / OpenSky Network).” | `flights/services.py`, `.env.example`, `requirements.txt` | `src/pages/user/TravelPages.jsx` | AirLabs adapter and explicit stored fallback exist; status endpoint fallback is tested. No AirLabs key was configured, and OpenSky is not implemented, so live display is unverified. | FAIL |
| 2 | “Responsive design.” | — | `src/styles.css`, `src/extras.css` | Responsive breakpoints are present in source; no visual browser audit was possible. | FAIL |
| 2 | State management: “JWT token handling”; “User session management”; “Flight and booking state control.” | `users/serializers.py`, API views | `src/context/AuthContext.jsx`, `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Auth context and Axios token/refresh flow present; travel pages own search/booking state; build passes. | PASS |
| 2 | Registration creates account with “status=(Pending).” | `users/serializers.py`, `users/models.py` | `src/pages/auth/AuthPages.jsx` | Registration serializer explicitly creates PENDING; workflow test verifies persisted value and blocked login. | PASS |
| 3 | Admin reviews pending users and “approves/rejects users.” | `users/views.py`, `config/urls.py` | `src/pages/admin/AdminPages.jsx` | Pending, approve, reject endpoints and UI actions exist; API tests cover permissions and transitions. | PASS |
| 3 | On approval, “an email notification goes to the user saying their account is activated. (Celery)” | `users/tasks.py`, `users/views.py`, `config/celery.py`, `.env.example` | `src/pages/admin/AdminPages.jsx` | Approval queues a Celery task; task sends activation email using local mail backend in test. Redis/broker/worker delivery is not verified; queue failure is surfaced. | FAIL |
| 3 | “Only approved users can log in”; “JWT token issued upon authentication.” | `users/serializers.py`, `users/views.py` | `src/pages/auth/AuthPages.jsx`, `src/context/AuthContext.jsx` | Pending/rejected login is refused; approved login returns JWT pair. Tests cover these states. | PASS |
| 3 | “Authenticated user searches flights”; filters “airport, date, availability.” | `flights/views.py` | `src/pages/user/TravelPages.jsx` | Search requires authenticated approved user and implements the named filters; tests cover auth and filters. | PASS |
| 3 | “View flight details, pricing, and availability”; “Select desired flight.” | `flights/views.py`, `flights/serializers.py` | `src/pages/user/TravelPages.jsx` | Detail API returns flight fields; selection and fare/seat UI consumes them; build passes. | PASS |
| 3 | “Reserve seats”; “Simulate payment process”; “Generate booking confirmation.” | `bookings/views.py`, `bookings/models.py` | `src/pages/user/TravelPages.jsx` | Conditional inventory update is in transaction; booking is marked paid/confirmed only after server success; tests verify fare, reference, and inventory. | PASS |
| 3 | “View all bookings in ‘My Trips’”; “Track flight status updates.” | `bookings/views.py`, `flights/views.py`, `flights/services.py` | `src/pages/user/TravelPages.jsx` | User-owned bookings list and status display call backend; live provider status remains unverified without provider credentials. | FAIL |
| 4 | User management: “View pending registrations”; “Approve/reject users”; “Manage user accounts.” | `users/views.py`, `users/serializers.py` | `src/pages/admin/AdminPages.jsx`, `src/pages/admin/UserManagementPage.jsx` | Pending/approve/reject and filtered directory/account activation exist; tests check admin-only access and account state. | PASS |
| 4 | Flight management: “Create/edit flight details”; “Update flight status (On-time/Delayed)”; “Monitor booking statistics.” | `flights/views.py`, `flights/serializers.py`, `bookings/views.py` | `src/pages/admin/AdminPages.jsx` | Admin create/edit/status and booking-statistics endpoints exist; status/create/stat tests pass. | PASS |
| 4 | API: `POST /api/auth/register/` (User registration, Public). | `config/urls.py`, `users/views.py` | `src/services/api.js`, `src/pages/auth/AuthPages.jsx` | Exact route/method registered; registration test returns 201; public permission. | PASS |
| 4 | API: `POST /api/auth/login/` (User login, Public). | `config/urls.py`, `users/views.py` | `src/services/api.js`, `src/pages/auth/AuthPages.jsx` | Exact route/method registered; approval-state/login tests pass; public permission. | PASS |
| 4 | API: `POST /api/auth/token/refresh/` (Refresh JWT, Authenticated). | `config/urls.py`, `users/views.py`, `users/serializers.py` | `src/services/api.js` | Exact route/method registered; test refreshes with a refresh JWT and rejects revoked approval. It uses refresh-token proof rather than an unexpired access token, as expected for JWT refresh. | PASS |
| 4 | API: `GET /api/flights/search/` (Search flights, Authenticated). | `config/urls.py`, `flights/views.py` | `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Exact route/method and filters registered; authenticated filtering test passes. | PASS |
| 4 | API: `GET /api/flights/{id}/` (Flight details, Authenticated). | `config/urls.py`, `flights/views.py` | `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Exact route/method registered; detail assertion in flight API test returns 200 for approved user. | PASS |
| 4 | API: `POST /api/bookings/` (Create booking, Authenticated). | `config/urls.py`, `bookings/views.py` | `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Exact route/method registered; create, seat reservation, and auth ownership tests pass. | PASS |
| 4 | API: `GET /api/bookings/` (User bookings, Authenticated). | `config/urls.py`, `bookings/views.py` | `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Exact route/method registered; queryset is scoped to current user; tests verify list and ownership. | PASS |
| 5 | API: `GET /api/bookings/{id}/` (Booking details, Authenticated). | `config/urls.py`, `bookings/views.py` | `src/services/api.js`, `src/pages/user/TravelPages.jsx` | Exact route/method registered; test retrieves own booking and gets 404 for another user's booking. | PASS |
| 5 | API: `GET /api/admin/users/pending/` (Pending users, Admin). | `config/urls.py`, `users/views.py` | `src/services/api.js`, `src/pages/admin/AdminPages.jsx` | Exact route/method registered with admin permission; workflow test retrieves list; non-admin receives 403. | PASS |
| 5 | API: `POST /api/admin/users/{id}/approve/` (Approve user, Admin). | `config/urls.py`, `users/views.py` | `src/services/api.js`, `src/pages/admin/AdminPages.jsx` | Exact route/method registered; test confirms status and email enqueue call. | PASS |
| 5 | API: `GET /api/admin/flights/` (Flight management, Admin). | `config/urls.py`, `flights/views.py` | `src/services/api.js`, `src/pages/admin/AdminPages.jsx` | Exact route/method registered with admin permission; admin list/create view; non-admin access tested as denied. | PASS |
| 5 | API: `PUT /api/admin/flights/{id}/status/` (Update status, Admin). | `config/urls.py`, `flights/views.py` | `src/services/api.js`, `src/pages/admin/AdminPages.jsx` | Exact route/method registered; admin status update test passes and non-admin is forbidden. | PASS |
| 5 | Priority: backend foundation, core APIs, frontend implementation, “My Trips” management. | Backend apps and API routes listed above | Auth, travel and admin pages listed above | Backend and frontend code exists; build and backend tests exercise the ordered core workflow. | PASS |
| 6 | “Add styling and responsiveness”; “Include error handling”; “Prepare README and setup instructions.” | API serializers/views return validation errors; backend `README.md` | `src/styles.css`, `src/extras.css`, frontend `README.md` | Form/API error paths and docs inspected; responsive source rules exist. No browser visual check. | FAIL |
| 6 | “Use Simple JWT”; “Configure CORS properly”; “Build responsive React components”; “Include form validation.” | `requirements.txt`, `config/settings.py`, `users/serializers.py` | `src/pages/auth/AuthPages.jsx`, `src/styles.css`, `src/extras.css` | SimpleJWT dependency/settings, Vite CORS origin test, serializer/password validation and client validation source present. Visual responsiveness remains unverified. | FAIL |
| 6 | Deliverables: “Complete Django/DRF backend”; “Complete React frontend”; “Models and migrations”; “Working API endpoints”; “Authentication system.” | `config/`, apps, migrations, `requirements.txt` | React source, `package.json` | Django check/migration check and API tests pass; frontend build passes. | PASS |
| 6 | Functional checklist: registration/approval, flight search/booking, admin user management, status updates, My Trips. | `users/`, `flights/`, `bookings/` | `src/pages/` | Source and backend tests substantiate core flows; live provider status and visual/browser journey are exceptions. | FAIL |
| 7 | Documentation: “README.md with project setup”; “Installation guide”; “API documentation”; “Environment configuration steps.” | `README.md`, `.env.example`, `requirements.txt` | `README.md`, `.env.example`, `package.json` | Both READMEs document setup, environment, endpoints and dependencies; setup commands and environment templates are present. | PASS |
| 7 | Evaluation: “Functionality: All core features working”; “Code Quality”; “Security”; “API Design”; “Intuitive UI and responsive layout”; “Clear error handling”; “Smooth end-to-end flow”; “Complete documentation”; “Easy to run and test.” | Project source/tests/docs | Project source/build/docs | Functional tests and builds provide partial evidence. Live email, live provider, browser visual and end-to-end run were not verified; therefore the full evaluation claim cannot be certified. | FAIL |
| 8 | GitHub repository contains “Source code (Backend + Frontend)”, README, `requirements.txt` and `package.json`. | Backend source and `requirements.txt` | Frontend source, README and `package.json` | Required files are present in local project directories. GitHub publication/shared-repository state was not checked or performed. | FAIL |
| 8 | README includes “Project overview & features”; “Setup steps (backend & frontend)”; “API documentation”; “Admin credentials for testing.” | `README.md` | `README.md` | Overview, features, setup, endpoint tables and instructions to create a local superuser are documented. No fixed test credential pair is provided; the credential subrequirement is not fully satisfied. | FAIL |
| 8 | Submission: “Push final code to GitHub”; ensure repository “public or shared”; email repo link, name/contact and notes to `yuaisoftsolutions@gmail.com`. | — | — | This is an external submission action and has not been performed. No message was sent. | NOT IMPLEMENTED |
| 8–9 | Deadline, extension, clarification, support contact and company identity information. | `README.md` | `README.md` | Company support email, website and address are now documented in both READMEs. The PDF gives conflicting deadline values (2 days on p1, 3 days on p8); this source-document conflict is recorded below. | PASS |
| 9 | Success tips: “Test each component as you go”; “Prioritize: Registration → Approval → Login → Search → Book”; “Document while developing.” | Backend tests and READMEs | Frontend build and README | Tests/docs exist and the key workflow is covered; there is no recorded test history for each development step. | PASS |

## Exact API contract inventory

Required PDF methods and paths remain registered as specified. The PDF describes refresh as authenticated; implementation accepts the refresh JWT itself as the credential, which permits refreshing after access-token expiration. Extra CRUD methods are provided on existing detail paths and do not replace the required routes.

| Method | PDF endpoint | Access in PDF | Registered implementation | Status |
|---|---|---|---|---|
| POST | `/api/auth/register/` | Public | `config/urls.py` → `RegisterView` | PASS |
| POST | `/api/auth/login/` | Public | `config/urls.py` → `LoginView` | PASS |
| POST | `/api/auth/token/refresh/` | Authenticated | `config/urls.py` → `ApprovedTokenRefreshView` | PASS |
| GET | `/api/flights/search/` | Authenticated | `config/urls.py` → `FlightSearchView` | PASS |
| GET | `/api/flights/{id}/` | Authenticated | `config/urls.py` → `FlightDetailView` | PASS |
| POST | `/api/bookings/` | Authenticated | `config/urls.py` → `BookingListCreateView` | PASS |
| GET | `/api/bookings/` | Authenticated | `config/urls.py` → `BookingListCreateView` | PASS |
| GET | `/api/bookings/{id}/` | Authenticated | `config/urls.py` → `BookingDetailView` | PASS |
| GET | `/api/admin/users/pending/` | Admin | `config/urls.py` → `PendingUsersView` | PASS |
| POST | `/api/admin/users/{id}/approve/` | Admin | `config/urls.py` → `ApproveUserView` | PASS |
| GET | `/api/admin/flights/` | Admin | `config/urls.py` → `AdminFlightListView` | PASS |
| PUT | `/api/admin/flights/{id}/status/` | Admin | `config/urls.py` → `AdminFlightStatusView` | PASS |

Additional CRUD routes/methods, also documented in both READMEs:

| Method | Endpoint | Purpose / guard |
|---|---|---|
| PUT / PATCH / DELETE | `/api/bookings/{id}/` | Owner may adjust seat count or cancel; inventory is returned on cancellation. |
| PUT / PATCH / DELETE | `/api/admin/flights/{id}/` | Admin may edit/delete; deletion is blocked if bookings reference the flight. |
| PUT / PATCH / DELETE | `/api/admin/users/{id}/` | Admin account state management/deletion; self/last-admin deletion and booked-user deletion are blocked. |

## Project configuration and documentation checks

| Item | Evidence | Status |
|---|---|---|
| Backend dependencies | `D:\airbooking.backend\requirements.txt` includes Django, DRF, SimpleJWT, CORS, dotenv, Celery/Redis, requests. | PASS |
| Frontend dependencies and scripts | `D:\airbooking.frontend\package.json` includes React, Vite, Router, Axios, Tailwind/Lucide and dev/build/preview scripts. | PASS |
| Setup and environment docs | Both project READMEs and `.env.example` files document setup and config; backend README contains API list and admin setup. | PASS |
| Admin test credentials | README explains creating a local superuser, but has no fixed credentials for a reviewer. | FAIL |
| npm dependency audit | `npm audit` previously reported zero vulnerabilities. | PASS |

## Verification run and evidence limits

- `python manage.py test --verbosity 1`: PASS, 15 tests in 43.91 seconds; system check clean.
- `python manage.py check`: PASS, no issues. `python manage.py makemigrations --check --dry-run`: PASS, no changes detected.
- `npm.cmd run build`: PASS, Vite production build generated successfully.
- An earlier `npm audit` reported 0 vulnerabilities. The current audit could not reach `registry.npmjs.org` in this restricted network environment, so a fresh check is unverified.
- Redis/Celery worker delivery was not run. Local Celery task execution using Django's in-memory mail backend had passed earlier.
- No AirLabs API key was configured; live third-party status data was not verified.
- No interactive browser was available for visual layout checks or a live browser-to-Django user journey.

## Remaining issues

1. **Live status is unverified**: no AirLabs key was configured; OpenSky is not implemented. The project has an AirLabs adapter and explicit stored-status fallback.
2. **Celery delivery is unverified in deployment-like conditions**: Redis, a Celery worker and real mail backend must be configured and exercised.
3. **UI visual/responsive and live end-to-end checks remain unverified**: source breakpoints exist, but no browser-driven audit ran.
4. **No fixed admin credentials are in README**: a local administrator can be created with `createsuperuser`; an evaluator needing a running deployment must receive credentials through a private channel.
5. **Submission is outstanding**: GitHub push/public-or-shared visibility and emailing the repository details to the assignment contact were not done.
6. **The assignment PDF has conflicting deadline instructions**: page 1 says 2 calendar days, while page 8 says 3 calendar days. Treat the applicable deadline as requiring clarification from the assignment contact.
7. **Fresh npm advisory audit is unverified**: npm registry access failed during this pass, though an earlier audit reported zero vulnerabilities.
