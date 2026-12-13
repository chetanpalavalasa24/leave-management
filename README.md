# CLV Chetan Leave Management

A two-part leave-management application built with Flask. Employees can create accounts, submit and manage leave requests, and track decisions. Administrators can review requests, approve or reject them, and view request totals.

## Features

- Employee registration and sign-in; public registration always creates an Employee account.
- Role-protected employee and administrator pages and API operations.
- Leave request creation, editing, cancellation, filtering, and status tracking.
- Admin approval and rejection with an optional comment.
- REST API authentication using JWTs. The browser communicates through the Flask client, which keeps the API token in a server-side session.
- Leave-list caching for 60 seconds, invalidated after leave changes.
- Input validation, database migrations, activity/security logging, and automated API/client tests.
- Responsive interface with a warm, neutral visual theme.

## Requirements

- Python 3.8 or newer
- pip

The API and client have separate dependency files. From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r api_app/requirements.txt
python -m pip install -r client_app/requirements.txt
cp .env.example .env
```

Set `API_SECRET_KEY`, `JWT_SECRET_KEY`, and `CLIENT_SECRET_KEY` in `.env` to long, unique random values before starting the applications. `.env` contains local secrets and must never be committed. The example database is SQLite for local development.

## Initialize the database

From the project root:

```bash
cd api_app
flask --app run db upgrade
python seed.py
cd ..
```

The seed script creates or refreshes the local demonstration accounts:

| Role | Email | Default password |
|---|---|---|
| Admin | `admin@gmail.com` | `admin@123` |
| Employee | `employee@gmail.com` | `employee@123` |

These are development-only credentials. Change them for any shared or deployed environment. Set `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and `EMPLOYEE_PASSWORD` in `.env` to override the defaults; rerunning the seed script updates the seeded users' passwords.

## Run the applications

Start each application in a separate terminal, from the indicated directory:

```bash
cd api_app
python run.py
```

```bash
cd client_app
python run.py
```

Open <http://127.0.0.1:5001>. By default, the API listens on port `5000` and the client on port `5001`. Configure `API_PORT`, `CLIENT_PORT`, and `API_BASE_URL` in `.env` if needed. The development servers bind to localhost and use HTTP; they are not production servers.

## API overview

The API is available under `/api` on the API server. Protected endpoints require an `Authorization: Bearer <token>` header.

| Method | Endpoint | Purpose |
|---|---|---|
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

The API also exposes `GET /api/health` for a basic health check. Authorization is enforced by the API, not only by the UI.

## Tests

Run both test suites from the project root with the virtual environment active:

```bash
python -m pytest -q
```

The API tests use an isolated in-memory SQLite database. Client tests use a temporary session directory and mock API requests. The evaluation run captured in `screenshots/10-pytest-results.png` completed with **20 passed**; Flask-Session emitted deprecation warnings.

## Evaluation screenshots

The `screenshots/` folder contains the requested evaluation evidence:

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
| `12-activity-security-logs.png` | Activity and security log output |
| `13-employee-signup.png` | Employee registration page |

## Logs and local data

The API and client write operational logs under `logs/`. The SQLite database, logs, local environment file, and Flask session data are local runtime artifacts and are excluded by `.gitignore`. Do not add secrets, databases, logs, or session files to source control.

## Local repository status

The project is prepared for local Git tracking. No GitHub repository, remote, or push is configured yet.
