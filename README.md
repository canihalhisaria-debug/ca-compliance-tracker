# CA Compliance Tracker (FastAPI + SQLite)

A full-stack compliance tracking application for CA firms with authentication, client master records, compliance workflow tracking, reminders, dashboard analytics, and CSV export.

## Features

- Username/password login with roles (`admin`, `staff`)
- Client Master CRUD
- Compliance tracking for GST, ITR, TDS, ROC
- Status + due date + completed date + remarks for each compliance item
- Real dashboard summary cards
- Search and filtering (compliance status + assigned staff)
- Reminder engine (overdue, due in 3 days, due in 7 days)
- CSV export with full client + compliance columns
- SQLite persistent database
- Placeholder integration services for future GST/ITR connectors

## Project Structure

- `backend/` - FastAPI application, routers, DB models, seed logic, services
- `frontend/` - login/dashboard HTML + CSS + JS
- `database/` - SQLite DB storage (`compliance.db` generated on first run)
- `requirements.txt` - Python dependencies

## API Routes

- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET/POST /api/clients`
- `PUT/DELETE /api/clients/{client_id}`
- `PUT /api/compliance/{client_id}/{compliance_type}`
- `GET /api/dashboard/summary`
- `GET /api/reminders`
- `GET /api/export/clients.csv`

## Local Run Instructions

1. Create and activate virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

4. Open in browser:

- Login: `http://localhost:8000/`
- Dashboard: `http://localhost:8000/dashboard`
- API Docs: `http://localhost:8000/docs`

## Demo Credentials

- Admin: `admin` / `admin123`
- Staff: `staff1` / `staff123`

## Database Initialization

- Tables are auto-created at app startup.
- Sample CA office clients + compliance records are automatically seeded on first run.
- Data persists in `database/compliance.db`.

## Future Placeholders

- `backend/services/gst_integration_service.py`
- `backend/services/itr_integration_service.py`

These currently raise `NotImplementedError` and are intentionally placeholders.
