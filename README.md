# Warehouse Management System – Backend API

Django REST Framework API for warehouse storage management, pallet operations, shuttle monitoring, occupancy analytics, and role-based access control.

## Technology Stack

- Python 3
- Django 5.2
- Django REST Framework
- SQLite for local development
- PostgreSQL for hosted deployment
- JWT authentication using Simple JWT
- Gunicorn for production serving

## Features

### Authentication and Authorization

Three user roles:

- **ADMIN:** Full access, including user management.
- **AUDITOR:** Warehouse map, shuttle status, occupancy analytics, and activity history. Cannot perform pallet operations.
- **TECHNICIAN:** Warehouse map, shuttle status, and pallet operations. Cannot access analytics or user management.

JWT authentication protects API endpoints. Backend permissions enforce role restrictions.

### Warehouse Management

- 5×5 warehouse layout.
- A1 is the shuttle transfer point.
- 24 storage locations.
- One pallet per storage location.
- Occupied and available location tracking.

### Pallet Operations

- Load pallets with pallet number, barcode, product name, quantity, and destination.
- Automatically assign the first available storage location.
- Unload pallets and remove them from active warehouse stock.
- Record load and unload activity.

### Shuttle Monitoring

- Shuttle identifier.
- Current status.
- Battery percentage.

### Occupancy Analytics

- Current occupied and free storage counts.
- Seven-day occupancy history.
- Warehouse activity history.

The historical chart displays daily occupied and free storage counts using reproducible sample history.

### Health Check

`GET /health/`

Returns service health without requiring authentication.

## Local Setup

### Prerequisites

- Python 3.10+
- pip
- Git

### Clone the repository

```bash
git clone https://github.com/mstkarthik/warehouse-api.git
cd warehouse-api
```

### Create virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure environment variables

Set local demo credentials before running the seed command:

```powershell
$env:EVAL_ADMIN_PASSWORD = "your-local-admin-password"
$env:EVAL_AUDITOR_PASSWORD = "your-local-auditor-password"
$env:EVAL_TECHNICIAN_PASSWORD = "your-local-technician-password"
```

Optional database configuration:

```powershell
$env:SQLITE_PATH = "db.sqlite3"
```

Without `DATABASE_URL`, the application uses SQLite.

### Apply migrations

```powershell
python manage.py migrate
```

### Seed demonstration data

```powershell
python manage.py seed_demo
```

This command initializes warehouse locations, shuttle data, demo users, and occupancy history. It can be run repeatedly.

Default local usernames:

- `admin1`
- `auditor1`
- `technician1`

Passwords are supplied through environment variables and are not committed to the repository.

### Run the API

```powershell
python manage.py runserver
```

API base URL:

`http://127.0.0.1:8000/api/`

Health check:

`http://127.0.0.1:8000/health/`

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Authenticate user |
| POST | `/api/auth/token/refresh/` | Refresh JWT |
| GET | `/api/auth/me/` | Current user details |
| GET | `/api/auth/users/` | List users (Admin) |
| POST | `/api/auth/users/` | Create user (Admin) |
| GET | `/api/warehouse/map/` | Warehouse map |
| POST | `/api/warehouse/pallets/load/` | Load pallet |
| POST | `/api/warehouse/pallets/unload/` | Unload pallet |
| GET | `/api/warehouse/shuttle/status/` | Shuttle status |
| GET | `/api/warehouse/dashboard/` | Occupancy analytics |
| GET | `/api/warehouse/activities/` | Activity history |

Authentication uses JWT Bearer tokens.

Example:

```http
Authorization: Bearer <access_token>
```

## Database Configuration

### Local development

SQLite is used by default.

Optional environment variable:

`SQLITE_PATH`

### Hosted deployment

Set `DATABASE_URL` to a PostgreSQL connection string.

The application uses `dj-database-url` and the PostgreSQL driver to configure the hosted database.

Never commit database credentials or connection strings.

## Production Deployment

The backend can be deployed as a Python web service.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
python manage.py migrate --noinput && python manage.py seed_demo && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

Health check path:

`/health/`

Configure production environment variables in the hosting provider:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`
- `DATABASE_URL`
- `CORS_ALLOWED_ORIGINS`
- `EVAL_ADMIN_USERNAME`
- `EVAL_ADMIN_PASSWORD`
- `EVAL_AUDITOR_USERNAME`
- `EVAL_AUDITOR_PASSWORD`
- `EVAL_TECHNICIAN_USERNAME`
- `EVAL_TECHNICIAN_PASSWORD`

Hosted demo usernames:

- `demo_admin`
- `demo_auditor`
- `demo_technician`

Use separate disposable passwords for hosted evaluation. Do not commit secrets.

## Testing

Run backend tests:

```powershell
python manage.py test
```

Run Django system checks:

```powershell
python manage.py check
```

## Design and Assumptions

- A1 is reserved as the shuttle transfer point and is not used for pallet storage.
- Each storage location can contain at most one pallet.
- Loading automatically selects an available storage location.
- Unloading removes the pallet from active stock and records the operation.
- Warehouse activity records provide an audit trail.
- The seven-day occupancy history uses reproducible sample data and the current day's actual warehouse occupancy.