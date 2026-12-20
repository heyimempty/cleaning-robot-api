# Cleaning Robot API

FastAPI service for a cleaning robot. Upload a floor map, run cleaning sessions on it and query their history as CSV. Sessions are stored in SQLite. The project ships with a Dockerfile, a Docker Compose setup and a pytest suite.

## Features

- `POST /api/v1/set-map`: upload a floor map as a `.txt` or `.json` file. The most recent upload is the active map.
  - `.txt`: one row per line, `o` for a walkable tile and `x` for an obstacle. All rows must have the same length.
  - `.json`: an object with `rows`, `cols` and a `tiles` list of `{x, y, walkable}`.
- `POST /api/v1/clean?model=base|premium`: simulate a cleaning run on the active map. The body holds a start tile, a list of actions (`direction` of `north`, `east`, `south` or `west`, and `steps`) and an optional `previously_clean` list of tiles. The response lists the cleaned tiles. Moving into an obstacle or off the map is rejected with a 400. The `premium` model skips tiles listed in `previously_clean`; `base` does not.
- `GET /api/v1/history`: download all recorded cleaning sessions as `history.csv` (id, start time, final state, number of actions, number of cleaned tiles, duration). Returns 404 when there are none.
- Interactive API docs at `/docs`.

## Tech stack

- Python 3.12
- FastAPI and Uvicorn
- SQLModel on SQLite
- pydantic-settings for configuration
- pytest and httpx for tests
- Docker and Docker Compose

## Project layout

```
.
├─ src/cleaning_robot/
│  ├─ main.py             # FastAPI app
│  ├─ api/v1/             # router and endpoints (set_map, clean, history)
│  ├─ config/             # settings and dependencies
│  ├─ database/           # engine, models and CRUD helpers
│  ├─ schemas/            # request models
│  └─ services/           # map parsing and cleaning simulation
├─ tests/                 # pytest suite and sample maps (tests/test_files)
├─ .env.example           # copy to .env
├─ requirements.txt
├─ Dockerfile
└─ docker-compose.yml
```

## Configuration

Copy the example file and edit it if needed:

```bash
cp .env.example .env
```

Variables: `DB_NAME` (SQLite file name) and `DB_DIR` (folder that holds it). The defaults are `cleaning_sessions.db` and `./data`.

## Run locally

Create a virtual environment and install the dependencies.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Start the server and open <http://localhost:8000/docs>:

```bash
uvicorn src.cleaning_robot.main:app --reload --host 0.0.0.0 --port 8000
```

## Run with Docker

```bash
docker compose up --build
```

The API is served on <http://localhost:8000/docs> with hot reload. Compose bind-mounts `./src`, `./tests` and `./data` into the container, so code changes reload the server and the SQLite file persists in `./data`. This setup is meant for development; a production deployment would use an immutable image and a named volume or an external database.

## Run the tests

Locally:

```bash
pytest -q
```

In Docker:

```bash
docker compose run --rm api pytest -q
```

## Authors

- Gil Silva
