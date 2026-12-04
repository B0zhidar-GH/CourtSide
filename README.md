# CourtSide

CourtSide is a web application for managing amateur tennis tournaments. It allows players to discover tournaments, register as participants, follow match results, and track rankings. Tournament organizers can manage applications, schedule matches, and publish results.

**Live application:** https://courtside-app-homu.onrender.com/

## Features

- User registration, login, logout, and profile management.
- Tournament creation, editing, and deletion.
- Tournament applications and organizer approval.
- Player capacity management.
- Match scheduling and result submission.
- Automatic tournament bracket advancement.
- Player rankings and tournament awards.
- Community comments on tournaments and matches.
- Player notifications.
- REST API for retrieving tournament information.

## Technologies

- Python
- Django
- Django REST Framework
- PostgreSQL
- SQLite for local development
- HTML and CSS
- WhiteNoise
- Gunicorn
- asyncio-based notification worker

## Installation and local setup

### 1. Clone the repository

```bash
git clone https://github.com/B0zhidar-GH/CourtSide.git
cd CourtSide
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

The application supports the following environment variables:

| Variable | Description |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Enables or disables debug mode |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins |
| `DATABASE_URL` | Database connection URL |

For local development, the application uses SQLite when `DATABASE_URL` is not configured.

Never commit production secrets or database credentials to the repository.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Start the development server

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

## Asynchronous notifications

CourtSide includes an asyncio-based notification worker.

To start the worker locally, open a second terminal, activate the virtual environment, and run:

```bash
python manage.py run_notification_worker
```

The worker checks for pending notification tasks, processes them, and records their status.

The worker must be running separately from the Django web server for queued notifications to be processed.

## REST API

CourtSide provides a RESTful API built with Django REST Framework.

### Available endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tournaments/` | Retrieves a list of all tournaments |
| GET | `/api/tournaments/<id>/` | Retrieves details of a specific tournament |

### Permissions

The tournament API endpoints are publicly accessible. Users do not need to authenticate to retrieve tournament information.

The API is read-only. Creating, updating, and deleting tournaments through these endpoints is not permitted.

### Example response

A tournament detail request returns JSON similar to:

```json
{
  "id": 1,
  "name": "Summer Tennis Cup",
  "description": "Amateur tennis tournament",
  "location": "Sofia",
  "surface": "hard",
  "start_date": "2026-12-10",
  "end_date": "2026-12-12",
  "max_players": 16,
  "organizer": 1,
  "status": "upcoming",
  "category": 250,
  "created_at": "2026-12-01T10:00:00Z"
}
```

The example values are illustrative.

## Running tests

Run the automated test suite with:

```bash
python manage.py test
```

The project currently contains 19 automated tests.

## Deployment

CourtSide is deployed using Render.

**Live website:** https://courtside-app-homu.onrender.com/

The production environment uses PostgreSQL and environment variables for configuration.

The deployment uses:

- Gunicorn as the application server.
- WhiteNoise for static file serving.
- PostgreSQL as the production database.
- Django migrations to manage database schema changes.

The production environment requires the environment variables listed in the configuration section.

## License

This project was developed as a Django Advanced course examination project.
