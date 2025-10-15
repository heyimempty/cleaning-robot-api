
---

## 0) Environment variables

Copy and edit:

```bash
cp .env.example .env
```

Important vars: `DB_NAME`, `DB_DIR`.

---

## 1) Python setup

### Option A — venv

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Option B — pyenv + venv

```bash
pyenv install 3.12.0
pyenv local 3.12.0
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 2) Run locally

```bash
uvicorn src.cleaning_robot.main:app --reload --host 0.0.0.0 --port 8000
# open http://localhost:8000/docs
```

---

## 3) Run with Docker (hot reload)

Bind mounts keep code and DB files in sync for development.

```bash
docker compose up --build
# open http://localhost:8000/docs
```

* Hot reload enabled with
* Bind mounts:

  * `./src -> /app/src` (code, reload)
  * `./data -> /app/data` (SQLite persistence)

 **Production:** shouldn't use bind mounts. Use an immutable image and either a named volume or an external DB (e.g. Postgres).

---

## 4) Run tests

Local:

```bash
pytest -q
```

Docker:

```bash
docker compose run --rm api pytest -q
```

---

## 5) Project layout

```
.
├─ src/
│  └─ cleaning_robot/
│     └─ main.py          # app = FastAPI()
├─ tests/
├─ data/                  # dev SQLite (bind mounted)
├─ .env.example  -> copy to .env
├─ requirements.txt
├─ Dockerfile
└─ docker-compose.yaml
```

---

## 6) Tech choices

* **FastAPI** — modern async API framework, auto docs.
* **Uvicorn** — ASGI server, fast, reload in dev.
* **SQLModel** — type-safe models (Pydantic + SQLAlchemy), simple SQLite for dev.
* **pydantic-settings** — env-based typed config.
* **httpx** — async HTTP client, good for testing/integration.
* **python-multipart** — form/file uploads.
* **pytest** — testing framework.

SQLite + bind mount chosen for easy dev persistence; for prod, switch to named volume or managed DB.
