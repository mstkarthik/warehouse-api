# Warehouse Management System – Backend API

Django REST Framework API for warehouse storage management, pallet operations, shuttle monitoring, occupancy analytics, and role-based access control.

## Live Deployment

**Backend API:** https://warehouse-api-ocoh.onrender.com

**Health Check:** https://warehouse-api-ocoh.onrender.com/health/

**Frontend:** https://warehouse-ui-nine.vercel.app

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

JWT authentication protects API endpoints. Backend permission classes enforce role restrictions.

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

The historical chart uses reproducible sample history and the current day's actual warehouse occupancy.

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

### Configure demo credentials

Set local demo passwords before running the seed command:

```powershell
$env:EVAL_ADMIN_PASSWORD = "your-local-admin-password"
$env:EVAL_AUDITOR_PASSWORD = "your-local-auditor-password"
$env:EVAL_TECHNICIAN_PASSWORD = "your-local-technician-password"
```

Optional username overrides:

```powershell
$env:EVAL_ADMIN_USERNAME = "admin1"
$env:EVAL_AUDITOR_USERNAME = "auditor1"
$env:EVAL_TECHNICIAN_USERNAME = "technician1"
```

Without username overrides, the defaults are `admin1`, `auditor1`, and `technician1`.

Optional SQLite configuration:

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

This command initializes warehouse locations, shuttle data, demo users, and occupancy history.

**Important:** The demo user seeding command updates passwords for existing demo users. Run it only when intentionally initializing or refreshing demo data.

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
| GET | `/api/auth/users/<id>/` | Retrieve user (Admin) |
| POST | `/api/auth/users/<id>/reset-password/` | Reset password (Admin) |
| GET | `/api/warehouse/map/` | Warehouse map |
| POST | `/api/warehouse/pallets/load/` | Load pallet |
| POST | `/api/warehouse/pallets/unload/` | Unload pallet |
| GET | `/api/warehouse/shuttle/status/` | Shuttle status |
| GET | `/api/warehouse/dashboard/` | Occupancy analytics |
| GET | `/api/warehouse/activities/` | Activity history |

Authentication uses JWT Bearer tokens:

```http
Authorization: Bearer <access_token>
```

## Role Permissions

| Feature | Admin | Auditor | Technician |
|---|:---:|:---:|:---:|
| Login | ✓ | ✓ | ✓ |
| Warehouse map | ✓ | ✓ | ✓ |
| Shuttle status | ✓ | ✓ | ✓ |
| Load pallet | ✓ | ✗ | ✓ |
| Unload pallet | ✓ | ✗ | ✓ |
| Occupancy analytics | ✓ | ✓ | ✗ |
| Activity history | ✓ | ✓ | ✗ |
| User management | ✓ | ✗ | ✗ |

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

The backend is deployed as a Python web service on Render.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
python manage.py migrate && gunicorn config.wsgi:application
```

Health check path:

`/health/`

Configure these environment variables in the hosting provider:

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

The production CORS configuration must include the deployed frontend origin.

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