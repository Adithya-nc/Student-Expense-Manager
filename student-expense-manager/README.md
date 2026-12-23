# 💸 Student Expense Manager

A small Flask web app to track student expenses (add, filter, delete, category summary),
built to demonstrate a complete DevOps pipeline: **Git → CI/CD → Docker → Compose → Registry**.

## Project structure

```
src/            Flask application (app/, run.py)
tests/          Automated unit tests (14 tests)
docker/         Dockerfile
docs/           Architecture doc, Git workflow plan, report & demo guide
.github/workflows/ci.yml   CI/CD pipeline
docker-compose.yml         App + PostgreSQL stack
```

## Run locally in VS Code (SQLite, no Docker needed)

1. Open the folder in VS Code (`File > Open Folder`).
2. Open a terminal (`Ctrl + ~`) and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # macOS / Linux
   ```
3. Install dependencies: `pip install -r requirements-dev.txt`
4. Start the app: `python src/run.py`  (or press **F5** in VS Code)
5. Open http://localhost:5000

## Run the tests

```
pytest -v
```

## Run with Docker (App + PostgreSQL)

```
docker compose up --build
```
Open http://localhost:5000. Data is stored in the `pgdata` volume, so it survives
`docker compose down` (use `docker compose down -v` to wipe it).

Useful evidence commands:
```
docker images
docker ps
docker volume ls
docker network ls
docker inspect expense-app --format "{{.State.Health.Status}}"
```

## Push the image to a registry

**GitHub Container Registry** happens automatically from the pipeline on every push to `main`.

**Docker Hub (manual):**
```
docker login
docker tag student-expense-manager:latest <your-dockerhub-username>/student-expense-manager:latest
docker push <your-dockerhub-username>/student-expense-manager:latest
```

## API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| POST | `/add` | Add an expense |
| POST | `/delete/<id>` | Delete an expense |
| GET | `/api/expenses?category=Food&search=lunch` | JSON list (filterable by category and keyword) |
| GET | `/api/expenses/<id>` | Single expense JSON (404 if not found) |
| GET | `/api/summary` | JSON spending totals and category breakdown |
| GET | `/health` | Health check |
