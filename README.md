# Warehouse Management System – Frontend

A React and TypeScript web application for managing warehouse storage locations, pallet operations, shuttle status, occupancy analytics, and user access.

## Technology Stack

- React
- TypeScript
- Vite
- React Router
- Axios
- Recharts
- Lucide React
- Playwright

## Features

### Authentication and Role-Based Access

- Secure login using JWT authentication.
- Three roles: Admin, Auditor, and Technician.
- Protected application routes.
- Role-based frontend feature visibility, backed by backend authorization.

### Warehouse Management

- Interactive 5×5 warehouse grid.
- Visual distinction between free, occupied, and transfer locations.
- Select locations to inspect pallet information.
- Automatic warehouse map refresh every 5 seconds.

### Pallet Operations

- Load pallets with pallet number, barcode, product name, quantity, and destination.
- Automatically assign an available storage location.
- Unload pallets from occupied locations.
- Display operation success and failure messages.

### Shuttle Monitoring

- View shuttle identifier, current status, and battery percentage.

### Occupancy Analytics

- Current occupied and free storage counts.
- Occupancy percentage.
- Seven-day historical occupancy chart.
- Historical warehouse activity.

### User Management

Admin users can:
- Create Technician and Auditor accounts.
- Change user roles.
- Activate or deactivate accounts.
- Reset passwords.

## Prerequisites

- Node.js and npm
- Python and Django backend running locally
- Chromium browser installed through Playwright

## Installation

Clone the frontend repository:

```bash
git clone <FRONTEND_REPOSITORY_URL>
cd warehouse-ui
```

Install dependencies:

```bash
npm install
```

Install Playwright Chromium:

```bash
npx playwright install chromium
```

## Environment Configuration

Create a `.env` file in the project root:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

The backend must be running and accessible at this address.

## Running the Application

Start the Django backend separately.

Start the frontend:

```bash
npm start
```

Open the local URL printed by Vite, normally:

`http://localhost:5173`

## Available Scripts

| Command | Description |
|---|---|
| `npm start` | Start the frontend development server |
| `npm run dev` | Start the Vite development server |
| `npm run build` | Build the production application |
| `npm run lint` | Run ESLint |
| `npm test` | Execute Playwright tests |

## Testing

Run the test suite:

```bash
npm test
```

The Playwright configuration uses Chromium and generates a JSON report.

To specify a custom JSON report location:

```powershell
$env:PLAYWRIGHT_JSON_OUTPUT_FILE="test-results/results.json"
npm test
```

Authentication tests require these environment variables:

- `EVAL_ADMIN_PASSWORD`
- `EVAL_AUDITOR_PASSWORD`
- `EVAL_TECHNICIAN_PASSWORD`

Set them locally before running the authentication tests. Never commit actual credentials.

## Backend

The frontend communicates with a Django REST Framework API.

Refer to the backend repository's README for database setup, migrations, demo data seeding, API endpoints, and backend configuration.

**Backend repository:** `<BACKEND_REPOSITORY_URL>`

## Security Notes

- JWT access tokens are stored in session storage.
- API requests use Bearer token authentication.
- Frontend role checks control feature visibility only; backend permissions enforce actual access.
- Environment files and credentials must not be committed.

## Project Documentation

- `DESIGN.md` – Architecture, role permissions, assumptions, and design decisions.
- `AI_USAGE.md` – AI assistance and verification disclosure.
