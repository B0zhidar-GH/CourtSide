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


The example values are illustrative.