# CourtSide

**CourtSide** is a Django web application for managing amateur tennis tournaments. It connects players and tournament organizers through a platform where users can discover tournaments, apply to participate, follow match results, and track player rankings.

Organizers can create and manage tournaments, review player applications, schedule matches, and publish results. The application also provides community features, notifications, and a read-only REST API.

**Live application:** https://courtside-app-homu.onrender.com/

**GitHub repository:** https://github.com/B0zhidar-GH/CourtSide

---

## Features

### User accounts and profiles
- User registration, login, and logout.
- Player profile management.
- Automatic assignment of user groups and permissions.
- Separate functionality for players and tournament organizers.

### Tournament management
- Create, edit, and delete tournaments.
- Submit tournament applications.
- Organizer approval of applications.
- Manage player capacity.
- View tournament information and participant lists.

### Matches and results
- Schedule tournament matches.
- Submit match results.
- Automatically advance winners through tournament brackets.
- Track completed matches and tournament progress.

### Rankings and awards
- Maintain player ranking statistics.
- Award points based on tournament results and categories.
- Display player rankings and tournament awards.

### Community and notifications
- Post comments on tournaments and matches.
- Receive player notifications.
- Process queued notifications using a separate asynchronous worker.

### REST API
- Retrieve a list of tournaments.
- Retrieve details of an individual tournament.
- Public, read-only API endpoints built with Django REST Framework.

---

## Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Web application framework |
| Django REST Framework | REST API |
| PostgreSQL | Production database |
| SQLite | Local development database |
| HTML and CSS | Frontend structure and styling |
| WhiteNoise | Static file serving |
| Gunicorn | Production application server |
| asyncio | Asynchronous notification processing |

---

## Installation and local setup

### 1. Clone the repository

```bash
git clone https://github.com/B0zhidar-GH/CourtSide.git
cd CourtSide
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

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
| `DJANGO_ALLOWED_HOSTS` | Comma-separated list of allowed hostnames |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated list of trusted origins |
| `DATABASE_URL` | Database connection URL |

For local development, SQLite is used when `DATABASE_URL` is not configured.

For production, configure the appropriate environment variables in the hosting platform.

**Security note:** Never commit production secret keys, database credentials, or other sensitive configuration values to the repository.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Configure user groups and permissions

Run the setup command to create and configure the required user groups:

```bash
python manage.py setup_groups
```

The command can be run again safely to ensure the groups and their permissions are configured.

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

---

## Asynchronous notifications

CourtSide includes an asynchronous notification worker that processes queued notification tasks separately from the Django web server.

To start the worker locally:

1. Open a second terminal.
2. Activate the virtual environment.
3. Run:

```bash
python manage.py run_notification_worker
```

The worker must run separately from the Django development server for queued notifications to be processed.

---

## REST API

CourtSide provides a read-only REST API using Django REST Framework.

### Available endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/api/tournaments/` | Retrieves a list of tournaments |
| GET | `/api/tournaments/<id>/` | Retrieves details of a specific tournament |

### Permissions

Both endpoints are publicly accessible. Authentication is not required to retrieve tournament information.

The API is read-only. Creating, updating, or deleting tournaments through these endpoints is not permitted.

### Example response

A request to `/api/tournaments/1/` returns JSON similar to:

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

*The example values are illustrative.*

---

## Running tests

The project includes an automated test suite covering application functionality.

Run the tests with:

```bash
python manage.py test
```

The project currently contains **19 automated tests**.

---

## Deployment

CourtSide is deployed on **Render**.

**Live application:** https://courtside-app-homu.onrender.com/

The production environment uses PostgreSQL, while static files are served using WhiteNoise.

### Production configuration

The deployment uses:

- **Gunicorn** as the WSGI application server.
- **PostgreSQL** as the production database.
- **WhiteNoise** for static file serving.
- **Django migrations** for database schema management.
- **Environment variables** for production configuration.

### Render build command

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py setup_groups
```

### Render start command

```bash
gunicorn courtside.wsgi:application
```

The production service requires the environment variables described in the configuration section.

---

## Project purpose

CourtSide was developed as a Django Advanced course examination project.

The project demonstrates the use of Django models, views, forms, authentication, permissions, database relationships, class-based views, REST API development, automated testing, and production deployment.

---

## License

This project was developed for educational purposes as part of a Django Advanced course examination.