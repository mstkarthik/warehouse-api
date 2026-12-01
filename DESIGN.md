# Warehouse Management System – Design Document

## 1. Overview

The Warehouse Management System is a full-stack application designed to monitor warehouse storage locations, manage pallet loading and unloading, track shuttle status, and provide historical occupancy analytics.

The warehouse consists of a 5×5 grid containing 25 locations. A1 is reserved as a transient transfer point, while the remaining 24 locations are used for pallet storage.

The application follows a React + TypeScript frontend and Django REST Framework backend architecture.

## 2. Technology Stack

### Frontend
- React
- TypeScript
- Vite
- React Router
- Axios
- Recharts
- Lucide React
- Playwright

### Backend
- Python
- Django
- Django REST Framework
- Django Simple JWT
- SQLite
- Django ORM

## 3. Application Architecture

The application follows a client-server architecture.

```text
                 React Frontend
                       |
                 Axios HTTP Client
                       |
                  REST API
                       |
              Django REST Framework
                       |
                Authentication
                  JWT / RBAC
                       |
                 API Services
                       |
                  Django ORM
                       |
                   SQLite
```

The frontend handles presentation, navigation, form validation, and user interactions.

The backend handles authentication, authorization, business rules, validation, database operations, and activity recording.

## 4. Warehouse Layout

The warehouse contains 25 locations arranged in five rows and five columns.

| Location | Purpose |
|---|---|
| A1 | Transient transfer point |
| A2–E5 and remaining storage cells | Pallet storage |

There are 24 storage locations available for pallets.

Each storage location can contain a maximum of one pallet.

The transfer point A1 is excluded from storage capacity and occupancy calculations.

### Location Status

- FREE: No pallet is assigned.
- OCCUPIED: A pallet is assigned.
- TRANSFER: Reserved for temporary transfer operations.

The frontend uses distinct visual indicators and status labels to distinguish these states.

## 5. User Roles and Permissions

| Feature | Admin | Auditor | Technician |
|---|---|---|---|
| Login | Yes | Yes | Yes |
| View warehouse map | Yes | Yes | Yes |
| View pallet details | Yes | Yes | Yes |
| View shuttle status | Yes | Yes | Yes |
| Load pallet | Yes | No | Yes |
| Unload pallet | Yes | No | Yes |
| View occupancy analytics | Yes | Yes | No |
| View activity history | Yes | Yes | No |
| Create users | Yes | No | No |
| Update user roles | Yes | No | No |
| Activate/deactivate users | Yes | No | No |
| Reset user passwords | Yes | No | No |

Backend permissions enforce access restrictions independently of frontend visibility.

## 6. Authentication

The application uses JWT-based authentication.

1. User submits username and password.
2. Frontend sends credentials to the login API.
3. Backend validates credentials.
4. Backend returns access and refresh tokens with user information.
5. Frontend stores tokens and user information in session storage.
6. Axios attaches the access token to authenticated requests.

Protected routes prevent unauthenticated users from accessing the dashboard.

## 7. Pallet Loading Workflow

1. Technician or Admin opens the Load Pallet form.
2. User enters pallet number, barcode, product name, quantity, and destination.
3. Frontend submits the request to the backend.
4. Backend validates the input and checks pallet and location availability.
5. Backend assigns the first available storage location.
6. Pallet and activity records are saved.
7. Frontend displays the operation result and refreshes warehouse information.

Duplicate pallet numbers, duplicate barcodes, invalid quantities, and unavailable storage capacity are handled by backend validation.

## 8. Pallet Unloading Workflow

1. Technician or Admin selects an occupied storage location.
2. User confirms the unload operation.
3. Frontend submits the selected location code.
4. Backend validates the location and pallet.
5. Backend records the unloading activity.
6. Pallet status changes to UNLOADED and its storage location is cleared.
7. The storage location becomes available again.

A1 is treated as a logical transient return point. The system does not model physical shuttle movement or retain unloaded pallets in warehouse stock.

## 9. Shuttle Monitoring

The system maintains a shuttle record containing:

- Shuttle identifier
- Current status
- Battery percentage
- Last updated timestamp

The application displays this information as read-only data.

No hardware integration or simulated shuttle movement is implemented.

## 10. Occupancy Analytics

The auditor dashboard provides:

- Total storage locations
- Occupied locations
- Free locations
- Occupancy percentage
- Seven-day historical occupancy chart

A1 is excluded from all storage calculations.

Historical values represent recorded daily occupancy snapshots. The current day's snapshot is based on the live warehouse state when the snapshot is created or updated.

Historical sample data is seeded reproducibly for demonstration purposes.

## 11. Live Data Refresh

The frontend periodically refreshes warehouse map and shuttle information every five seconds.

Occupancy analytics and activity history refresh every 30 seconds.

This polling approach allows multiple browser sessions to observe changes without requiring WebSockets.

## 12. Validation and Failure Handling

The system handles:

- Invalid or missing input fields.
- Duplicate pallet identifiers and barcodes.
- Empty storage capacity.
- Attempts to unload empty or invalid locations.
- Unauthorized operations.
- Invalid login credentials.
- API connectivity failures.

The backend is the source of truth for validation and permission enforcement. The frontend displays relevant success and error messages.

## 13. Design Trade-offs and Limitations

- SQLite is used for local development and demonstration.
- Polling is used instead of WebSockets to keep the implementation simple.
- Shuttle status is database-backed and does not represent real hardware.
- A1 is a logical transfer point rather than a physically simulated location.
- Historical occupancy includes reproducible sample records.
- The system does not implement distributed locking or automatic retry for concurrent pallet loading requests.
- JWT access tokens are stored in session storage; production deployments should use an appropriately secured token strategy and HTTPS.

## 14. Future Improvements

- PostgreSQL for production database workloads.
- WebSocket-based live updates.
- Real shuttle hardware integration.
- Advanced warehouse search and filtering.
- Detailed reporting and export functionality.
- Automated concurrency and load testing.
- More granular audit and operational reporting.
