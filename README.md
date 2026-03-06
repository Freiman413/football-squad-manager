# Alchemist — Football Squad Manager

A backend-focused web application for managing a football squad. Built with **FastAPI** and **SQLAlchemy**, with a minimal Jinja2 frontend that exists solely to make the data accessible — the real work happens at the database layer.

---

## What It Does

Alchemist lets you track everything that matters about a squad: who the players are, how they performed in each match, and how they compare across a season. You can register players, log matches, record individual appearances, and query aggregated stats — all backed by a relational PostgreSQL database with enforced business rules at every layer.

---

## Project Structure

```
alchemist/
├── main.py                  # App entry point, middleware, exception handlers
├── requirements.txt
├── .env                     # Environment config (not committed)
│
├── database/
│   ├── db.py                # Engine, session, Base
│   ├── models.py            # SQLAlchemy ORM models
│   ├── crud.py              # Write operations with validation
│   ├── query.py             # Read operations and aggregations
│   └── __init__.py
│
├── router/
│   ├── players_router.py    # Player API endpoints
│   ├── match_router.py      # Match & appearance endpoints
│   └── router_pages.py      # HTML page rendering
│
├── templates/
│   └── index.html           # Single-page Jinja2 template
│
└── static/
    └── style.css
```

---

## Data Models

### Player
The core entity. Stores identity, position, age, and FIFA rating.

| Field        | Type    | Notes                     |
|--------------|---------|---------------------------|
| id           | Integer | Primary key               |
| first_name   | String  |                           |
| last_name    | String  |                           |
| age          | Integer | 18–50                     |
| position     | String  |                           |
| fifa_rating  | Integer | 1–100                     |

### PhysicalProfile
Optional one-to-one extension of a player's record.

| Field        | Type    | Notes                     |
|--------------|---------|---------------------------|
| height_cm    | Integer | 100–250                   |
| weight_kg    | Integer | 40–200                    |
| body_fat_pct | Float   | 1.0–60.0                  |

### Match
A single fixture result.

| Field               | Type    | Notes                          |
|---------------------|---------|--------------------------------|
| opponent            | String  |                                |
| match_date          | Date    |                                |
| our_goals           | Integer | ≥ 0                            |
| opponent_goals      | Integer | ≥ 0                            |
| man_of_the_match_id | Integer | FK → players, nullable         |

### MatchAppearance
A player's individual performance in a specific match.

| Field          | Type    | Notes                          |
|----------------|---------|--------------------------------|
| player_id      | FK      | → players                      |
| match_id       | FK      | → matches                      |
| is_starter     | Boolean |                                |
| minutes_played | Integer | 0–90                           |
| goals          | Integer | Cannot exceed match total      |
| assists        | Integer |                                |
| yellow_cards   | Integer |                                |
| red_cards      | Integer | Max 1 per appearance           |

---

## Business Rules

The validation logic lives in `crud.py` and is enforced before any database write:

- A match can have **at most 11 starters**
- A player cannot have **more than one appearance per match**
- Goals recorded across all appearances **cannot exceed the match total**
- A player cannot receive **more than 1 red card** in a single appearance
- Minutes played is capped at **90**
- Physical profile fields are all-or-nothing on creation — you cannot partially create one
- Deleting a player **nullifies** their Man of the Match references rather than blocking the delete

---

## API Endpoints

### Players — `/player`

| Method | Path                      | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | `/player/`                | List all players                   |
| GET    | `/player/{id}`            | Full profile including physical    |
| POST   | `/player/`                | Create player (JSON)               |
| PUT    | `/player/{id}`            | Update age and/or FIFA rating      |
| DELETE | `/player/{id}`            | Remove player from squad           |
| POST   | `/player/{id}/profile`    | Add physical profile               |
| GET    | `/player/stats`           | Season stats for all players       |
| GET    | `/player/top`             | Top rated players (filterable)     |
| GET    | `/player/by-position`     | Player count grouped by position   |

### Matches — `/match`

| Method | Path                        | Description                      |
|--------|-----------------------------|----------------------------------|
| POST   | `/match/`                   | Create match (JSON)              |
| GET    | `/match/{id}/roster`        | Full roster for a match          |
| POST   | `/match/{id}/appearances`   | Log a player appearance (JSON)   |

Form-based equivalents also exist at `/player/create`, `/player/update`, `/player/delete`, `/match/create`, and `/match/appearance` — these are used by the HTML frontend and redirect back to the index on completion.

---

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL

### Database

Before running the server, create the database in PostgreSQL:
```bash
psql -U postgres
```

Then inside psql:
```sql
CREATE DATABASE alchemist;
\q
```
### Installation

```bash
git clone https://github.com/Freiman413/football-squad-manager.git
cd alchemist

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### Environment

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/alchemist
APP_NAME=Football Squad Manager
HOST=127.0.0.1
PORT=8000
DEBUG=true
```

### Running

```bash
python main.py
```

The app will be available at `http://127.0.0.1:8000`. The database tables are created automatically on startup via `Base.metadata.create_all`.

Interactive API docs are available at `http://127.0.0.1:8000/docs`.

---

## Frontend

The UI is intentionally minimal — a single `index.html` rendered server-side with Jinja2. It covers the main workflows (registering players, logging matches, viewing stats and rosters) but the design priority of this project is the data model and backend logic, not the interface.

---

## Tech Stack

| Layer       | Technology              |
|-------------|-------------------------|
| Framework   | FastAPI 0.134           |
| ORM         | SQLAlchemy 2.0          |
| Database    | PostgreSQL (psycopg2)   |
| Templating  | Jinja2                  |
| Server      | Uvicorn                 |
| Validation  | Pydantic v2             |