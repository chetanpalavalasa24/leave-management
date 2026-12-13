# CLV Chetan Leave Management

A leave-management application with two Flask services: a browser-facing client and a REST API. Employees can register, submit and track leave requests, and manage eligible pending requests. Administrators can review requests and approve or reject them.

## Features

- Employee registration and sign-in. Public registration always creates an Employee account.
- Employee and administrator dashboards with role-based access.
- Leave request creation, editing, cancellation, filtering, and status tracking.
- Admin approval or rejection with an optional comment.
- JWT-authenticated API. The client stores the API token in a server-side session and proxies browser actions to the API.
- Leave-list caching for 60 seconds, invalidated after leave changes.
- Input validation, database migrations, activity/security logging, and automated tests.

## Requirements

- Python 3.8 or newer
- pip
- A terminal with permission to create a virtual environment

The API and client each have a `requirements.txt`. They currently contain the same pinned dependencies. Use the repository root as the working directory for the commands below.

## Setup

### 1. Create and activate a virtual environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

With the virtual environment active:

```bash
python -m pip install --upgrade pip
python -m pip install -r api_app/requirements.txt
python -m pip install -r client_app/requirements.txt
```

### 3. Create and configure `.env`

Linux/macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the example values for `API_SECRET_KEY`, `JWT_SECRET_KEY`, and `CLIENT_SECRET_KEY` with three different, long random values. Generate a value with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Run the command separately for each key. Keep `.env` private and do not commit it. The SQLite database and localhost ports in `.env.example` are suitable for local development.

### Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `API_SECRET_KEY` | Flask API secret; required | None; set in `.env` |
| `JWT_SECRET_KEY` | Signs API access tokens; required | None; set in `.env` |
| `CLIENT_SECRET_KEY` | Flask client/session secret; required | None; set in `.env` |
| `DATABASE_URL` | SQLAlchemy database connection | `sqlite:///leave_management.db` |
| `API_BASE_URL` | API URL used by the client | `http://127.0.0.1:5000` |
| `API_PORT` | Local API port | `5000` |
| `CLIENT_PORT` | Local client port | `5001` |
| `ADMIN_EMAIL` | Seeded administrator email | `admin@gmail.com` |
| `ADMIN_PASSWORD` | Seeded administrator password | `admin@123` |
| `EMPLOYEE_PASSWORD` | Seeded demo employee password | `employee@123` |
| `COOKIE_SECURE` | Set secure cookies when using HTTPS | `false` |

The demo employee email is fixed as `employee@gmail.com`; `EMPLOYEE_PASSWORD` changes its password. Seeded passwords are for local development only. Use strong credentials outside a private local environment.

## Initialize the database

From the repository root, with the virtual environment active and `.env` configured:

```bash
cd api_app
flask --app run db upgrade
python seed.py
cd ..
```

The migration command creates or updates the SQLite schema. The seed script creates the demo users if they do not exist; if they do exist, it refreshes their details and passwords using the current environment values.

| Role | Email | Default password |
|---|---|---|
| Admin | `admin@gmail.com` | `admin@123` |
| Employee | `employee@gmail.com` | `employee@123` |

### Creating a migration after changing models

From the repository root:

```bash
cd api_app
flask --app run db migrate -m "describe the schema change"
flask --app run db upgrade
cd ..
```

Review the generated migration before applying it, especially for changes that may remove or transform data.

## Run the application

The API and client are separate processes. Start each in its own terminal from the repository root, with the virtual environment activated in both.

Terminal 1, start the API:

```bash
cd api_app
python run.py
```

Terminal 2, start the client:

```bash
cd client_app
python run.py
```

Open <http://127.0.0.1:5001> and sign in with one of the seeded accounts above. The API runs at <http://127.0.0.1:5000>; check it at <http://127.0.0.1:5000/api/health>. Keep both terminals running while using the app. These Flask development servers bind to localhost and are not intended for production deployment.

## Run the tests

Run both API and client tests from the repository root with the virtual environment active:

```bash
python -m pytest -q
```

Expected result: **20 passed**. To see each test name and result, run:

```bash
python -m pytest -v
```

Run only one suite if needed:

```bash
python -m pytest api_app/tests -q
python -m pytest client_app/tests -q
```

API tests use an isolated in-memory SQLite database. Client tests use a temporary session directory and mock API requests. Flask-Session 0.8 may emit deprecation warnings for its filesystem session configuration; these warnings are separate from test failures.

## API reference

The API is available under `/api` on the API server. Protected endpoints require an `Authorization: Bearer <token>` header.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/auth/register` | Register an Employee account |
| `POST` | `/api/auth/login` | Sign in and receive a JWT |
| `GET` | `/api/auth/me` | Retrieve the signed-in account |
| `GET` | `/api/auth/admin-check` | Check administrator access |
| `GET` | `/api/leaves` | List leave requests; Employees see only their own |
| `POST` | `/api/leaves` | Create a leave request |
| `GET` | `/api/leaves/<id>` | Retrieve a leave request |
| `PUT`, `PATCH` | `/api/leaves/<id>` | Update an eligible request |
| `DELETE` | `/api/leaves/<id>` | Cancel an eligible request |
| `PATCH` | `/api/leaves/<id>/decision` | Approve or reject a request (Admin only) |

Authorization is enforced by the API, not only by the browser UI.

## Troubleshooting

- **Missing secret key error:** confirm `.env` is in the repository root and contains non-empty `API_SECRET_KEY`, `JWT_SECRET_KEY`, and `CLIENT_SECRET_KEY` values.
- **Client cannot reach the API:** start both services, confirm the API is listening on `API_PORT`, and make sure `API_BASE_URL` matches it.
- **Address already in use:** choose unused `API_PORT` and `CLIENT_PORT` values in `.env`. If changing the API port, also update `API_BASE_URL`.
- **Database tables are missing:** run `flask --app run db upgrade` from inside `api_app/`.
- **`ModuleNotFoundError` while collecting tests:** activate the project virtual environment and run `python -m pytest` from the repository root. `pytest.ini` configures the root import path and test directories.
- **Login rejects the demo credentials:** run `python seed.py` from inside `api_app/` after configuring `.env`, then use the email/password values set there.

## Project layout

```text
api_app/       Flask REST API, database models, migrations, and API tests
client_app/    Browser-facing Flask app, templates, static assets, and client tests
logs/          Runtime application logs
screenshots/   Application and test-run screenshots
pytest.ini     Pytest test paths and import-path configuration
```

The API and client write operational logs under `logs/`. SQLite databases, environment secrets, logs, and Flask session data are local runtime files excluded by `.gitignore`; do not commit them.

## Screenshots

The `screenshots/` folder contains application and evaluation screenshots, including the test output:

| File | Contents |
|---|---|
| `01-premium-login.png` | Sign-in page |
| `02-employee-dashboard.png` | Employee dashboard |
| `03-apply-leave.png` | Apply-for-leave form |
| `04-leave-requests.png` | Employee leave request table |
| `05-edit-pending-request.png` | Edit pending request dialog |
| `06-admin-dashboard.png` | Admin dashboard |
| `07-admin-approval.png` | Approval decision dialog |
| `08-approved-request.png` | Approved request status |
| `09-rejected-request.png` | Rejected request status |
| `10-pytest-results.png` | Pytest results |
| `11-cache-hit-miss.png` | Cache HIT/MISS log output |
| `12-activity-security-logs.png` | Activity and security logs |
| `13-employee-signup.png` | Employee registration page |
