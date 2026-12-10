# Enterprise IT Service Desk: React frontend + Django REST backend

    servicedesk-fullstack/
    ├── backend/    Django 5 + Django REST Framework, token auth, PostgreSQL
    ├── frontend/   React 18 + Vite + React Router
    └── docker-compose.yml

## Run everything (one command)
    docker compose up --build
Open http://localhost:8080. The nginx container serves the React app and proxies
/api, /admin and /static to the Django backend.

## Run for development (two terminals)
Backend (SQLite, http://localhost:8000):

    cd backend
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python manage.py migrate && python manage.py seed_demo
    python manage.py runserver
    python manage.py test

Frontend (http://localhost:5173, proxies /api to the backend):

    cd frontend
    npm install
    npm run dev

## Demo logins
| Role | Username | Password |
|---|---|---|
| End user | user | user123 |
| Agent | agent1, agent2 | agent123 |
| Admin | admin | admin123 |

## REST API (all JSON, header `Authorization: Token <token>`)
| Method | Endpoint | Who |
|---|---|---|
| POST | /api/auth/login/ , /api/auth/logout/ | anyone / signed in |
| GET | /api/auth/me/ , /api/dashboard/ | signed in |
| GET, POST | /api/tickets/ (filters: status, priority, q, mine; POST accepts multipart attachment) | signed in |
| GET | /api/tickets/{id}/ | owner or support |
| POST | /api/tickets/{id}/comments/ | owner or support |
| POST | /api/tickets/{id}/update/ (status, assignee_id) | agent, admin |
| GET | /api/attachments/{id}/ , /api/tickets/export/ (CSV) | owner or support / support |
| GET | /api/agents/ | agent, admin |
| GET, POST | /api/kb/ , GET /api/kb/suggest/?title= | signed in (POST: support) |
| GET, POST | /api/users/ | admin |

## Features
- Roles with server-side enforcement (end users only see their own tickets)
- Impact x urgency priority matrix (P1 to P4), SLA deadlines and breach flags
- Load-balanced auto-assignment, enforced status workflow, internal notes, audit trail
- Attachments, knowledge base with live suggestions while typing, dashboard, CSV export
- Django admin at /admin/

## Before production
Set a strong DJANGO_SECRET_KEY, DJANGO_DEBUG=0, real DJANGO_ALLOWED_HOSTS and
DJANGO_CSRF_ORIGINS, and serve over HTTPS. Next steps: Celery SLA reminders,
email-to-ticket, JWT with refresh tokens, SSO/LDAP.
