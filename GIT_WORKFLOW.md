# Git Workflow Plan (Part A) — 5 members, 25+ commits

## Setup (Member 1)
```
git init
git branch -M main
git remote add origin https://github.com/<team>/student-expense-manager.git
```
Add the 4 teammates as collaborators on GitHub. Everyone runs `git clone <url>`.
Set identity: `git config user.name "Your Name"` and `git config user.email "you@mail.com"`.

## Who does what (suggested 30 commits)

| Member | Branch | Commits (examples) |
|--------|--------|--------------------|
| M1 (Lead) | `main` | 1 Initial folder structure · 2 Add .gitignore · 3 Add README · 4 Add requirements.txt · 5 Merge PRs |
| M2 | `feature/database` | 6 Add db.py · 7 Add SQLite schema · 8 Add PostgreSQL support · 9 Add retry on connect · 10 Add models.py |
| M3 | `feature/ui` | 11 Add index.html · 12 Add style.css · 13 Add stats cards · 14 Add category bars · 15 Add category filter |
| M4 | `feature/tests-ci` | 16 Add test file · 17 Add 3 core tests · 18 Add 5 more tests · 19 Add ci.yml build job · 20 Add test + artifact jobs |
| M5 | `feature/docker` | 21 Add Dockerfile · 22 Add .dockerignore · 23 Add docker-compose.yml · 24 Add volume + network · 25 Add healthchecks |
| All | docs | 26–30 Architecture doc, report screenshots, final README polish |

Rules: small commits, clear messages (`Add expense validation`, not `update`), never commit directly to `main` after the first commit.

## Branches and pull requests
1. `git checkout -b feature/ui`
2. Work, then `git add . && git commit -m "Add stats cards"`
3. `git push -u origin feature/ui`
4. Open a **Pull Request** on GitHub → a teammate writes **at least one review comment**
   (e.g. "Please rename this variable" / "Add a docstring here"), author fixes, reviewer approves, **Merge**.
5. Everyone: `git checkout main && git pull`.

Create at least two feature branches (you will have four).

## Deliberate merge conflict (take screenshots at every step)

1. On `main`, both branches start from the same commit. In `src/app/templates/index.html`
   find the line `<h1>💸 Student Expense Manager</h1>`.
2. **Member 2** on `feature/database`: change it to `<h1>💸 Expense Manager (DB)</h1>`, commit, push, merge to `main` first.
3. **Member 3** on `feature/ui`: change the *same line* to `<h1>🎓 Student Expenses</h1>`, commit, push.
4. Member 3 runs: `git checkout feature/ui` then `git merge main`
   → Git prints `CONFLICT (content): Merge conflict in src/app/templates/index.html`. 📸 **Screenshot 1**
5. Open the file in VS Code: it shows `<<<<<<<`, `=======`, `>>>>>>>` with
   **Accept Current / Accept Incoming / Accept Both** buttons. 📸 **Screenshot 2**
6. Choose the final heading (delete the markers), then:
   ```
   git add src/app/templates/index.html
   git commit -m "Resolve merge conflict in page heading"
   git push
   ```
   📸 **Screenshot 3** (clean file) and **Screenshot 4** (`git log --oneline --graph --all`).

## Evidence to collect
- `git log --oneline --graph --all` (shows 25+ commits and merges)
- `git shortlog -sn` (commits per member)
- GitHub: PR page with the review comment, Branches page, Insights → Contributors
