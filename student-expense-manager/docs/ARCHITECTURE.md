# DevOps Architecture Document

## 1. Application and components
**Student Expense Manager** lets students record expenses, filter by category and see
spending summaries.

| Component | Technology | Role |
|-----------|-----------|------|
| Web app / API | Python, Flask, Jinja2 | Routes, validation, UI |
| Database | SQLite (local) / PostgreSQL 16 (Docker) | Stores expenses |
| Web server | Gunicorn | Production WSGI server in the container |
| Tests | pytest / unittest | 14 automated unit tests |
| Container | Docker, Docker Compose | Packaging and multi-container run |
| CI/CD | GitHub Actions | Build, test, image artifact, registry push |
| Registry | GitHub Container Registry (Docker Hub optional) | Stores the image |

## 2. DevOps lifecycle stages applied

| Stage | What we do |
|-------|-----------|
| **Plan** | GitHub Issues / project board; tasks split across 5 members |
| **Code** | Feature branches, small commits, `.gitignore`, folder structure |
| **Build** | `pip install` + `compileall` in the pipeline; Docker image build |
| **Test** | `pytest` runs 14 unit tests on every push and pull request |
| **Release** | Image tagged `latest` and with the commit SHA |
| **Deploy** | `docker compose up` runs app + database together |
| **Operate** | Compose restart policy, named volume, user-defined network |
| **Monitor** | `/health` endpoint, Docker HEALTHCHECK, Actions run history, `docker logs` |

## 3. Collaboration and continuous feedback
- Every change goes through a **pull request** to `main` with at least one review comment.
- The pipeline runs on each PR, so reviewers see a green/red check before merging.
- A failed run emails the author and shows a failure notification job; fixes are pushed and re-checked.
- Merge conflicts are resolved in the PR and documented with screenshots.

## 4. Architecture diagram

```mermaid
flowchart LR
    Dev[Developer<br/>VS Code] -->|git push / PR| GH[GitHub Repository]
    GH -->|trigger| CI[GitHub Actions]
    subgraph Pipeline
      CI --> B[Build<br/>install + compile] --> T[Test<br/>pytest] --> A[Artifact<br/>Docker image]
    end
    A -->|push main| REG[(GHCR / Docker Hub)]
    REG -->|pull / build| DC[Docker Compose]
    subgraph Docker host
      DC --> APP[Flask app<br/>container]
      DC --> DB[(PostgreSQL<br/>container)]
      APP <-->|expense-net bridge| DB
      DB --- VOL[(pgdata volume)]
    end
    User[Student browser] -->|:5000| APP
    CI -.failure email.-> Dev
```

Paste the Mermaid block into https://mermaid.live to export a PNG for your report.
