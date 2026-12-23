# Report (10–12 pages, PDF) and Demo Guide

## Report outline (export from Word/Docs as PDF)

| # | Section | Pages | What to include |
|---|---------|-------|-----------------|
| 1 | Title page & team details | 1 | Names, roll numbers, repo URL |
| 2 | Objective & scope | 0.5 | Copy from the project spec, add your app |
| 3 | Tools used | 0.5 | Table from `docs/ARCHITECTURE.md` |
| 4 | **Architecture document** | 1.5 | Sections 1–3 of `docs/ARCHITECTURE.md` |
| 5 | Architecture + pipeline flow diagrams | 1 | Mermaid diagram exported as PNG |
| 6 | Part A: Git work | 2 | Commit graph, branches, PR + review, 4 conflict screenshots |
| 7 | Part C: CI/CD | 2 | Workflow file, green run, **red run** (broken test), fixed green run, failure email |
| 8 | Part D: Docker | 2 | `docker images`, `docker ps`, volumes, network, compose up, registry page |
| 9 | Test results | 0.5 | `pytest -v` output (14 passed) |
| 10 | Challenges & learnings | 0.5 | e.g. waiting for DB readiness → healthcheck + `depends_on` |
| 11 | Conclusion | 0.5 | |

## Deliberately failing the pipeline (Part C, item 9)
1. Branch `feature/break-test`. In `tests/test_app.py` change `self.assertEqual(summary["total"], 150.0)` to `151.0`.
2. Push → Actions shows ❌ on the **test** job and the failure notification job. 📸 Screenshot the run and the email.
3. Fix the number back to `150.0`, push → ✅. 📸 Screenshot.

## Docker evidence (Part D)
```
docker build -f docker/Dockerfile -t student-expense-manager:latest .
docker run -d -p 5000:5000 --name solo-app student-expense-manager:latest   # then: docker images ; docker ps ; docker rm -f solo-app
docker compose up --build -d
docker ps
docker volume ls
docker network inspect <project>_expense-net
docker compose down      # then "docker compose up" again → expenses are still there (volume proof)
```
(The solo run uses SQLite inside the container; the Compose run uses PostgreSQL.)

## 10-minute demo script
| Time | Show |
|------|------|
| 0–2 min | GitHub repo: structure, commit graph, branches, merged PR with review comment, conflict screenshots |
| 2–4 min | Make a tiny change (e.g. footer text) on a branch and push |
| 4–6 min | Actions run: build → test → artifact; show the earlier failed run and fixed run |
| 6–9 min | `docker compose up`; add expenses in the browser; `docker compose down`/`up`; data persists; `docker ps` shows `healthy` |
| 9–10 min | Registry page with the pushed image; answer viva questions |

## Likely viva questions
- Difference between an image and a container? · Why a volume? · Why a user-defined network (service names as DNS)?
- Why copy `requirements.txt` before `src/` in the Dockerfile (layer caching)?
- What triggers the pipeline? · Why do tests run before the image is built?
- What is a merge conflict and how did you resolve it?

## Marks checklist (25 + 3 bonus)
- Git (5): 25+ commits, 2+ branches, conflict, PR review ✔ `GIT_WORKFLOW.md`
- Architecture (4) ✔ `ARCHITECTURE.md`
- CI/CD (5): build + 3+ tests (14 included) + artifact + fail/success evidence ✔ `ci.yml`
- Docker (5): Dockerfile, volume, network, Compose, registry ✔
- Report/demo (4) ✔ this guide
- Bonus (3): healthchecks in Dockerfile and Compose ✔
