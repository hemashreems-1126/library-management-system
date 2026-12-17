# 📚 Library Management System: CI/CD with Harness CI + Docker Hub

A simple **Python Flask** web app (add, list, search, issue, return and delete books) with a full
**end-to-end CI/CD pipeline** built on **Harness CI**:

```
 Developer (VS Code)                GitHub                         Harness CI (Harness Cloud VMs)                 Docker Hub
 ───────────────────               ────────                       ───────────────────────────────                ──────────
  feature branch  ── git push ──▶  Pull Request ── webhook ──▶   Stage 1: Build and Test                      
                                     (PR trigger)                 clone ▸ pip install ▸ pytest ▸ JUnit report  
                                        │                         (✔ / ✘ status shown on the PR)               
                                        ▼ merge                                                                 
                                   main branch  ── webhook ──▶   Stage 1: Build and Test                       
                                     (push trigger)                     │ only if tests pass AND branch = main  
                                                                        ▼                                       
                                                                  Stage 2: Docker Build and Push  ── push ──▶  hemashreems/library-management-app
                                                                                                                 tags: latest, <short commit SHA>
                                                                                                                       │
                                                       Laptop: docker pull + docker run  ◀────────────────────────────┘
```

| Item | Value |
|---|---|
| Language / framework | Python 3.12, Flask 3 |
| Tests | pytest: **24 tests** (16 logic + 8 web), JUnit XML report |
| Container | Multi-stage `Dockerfile`, gunicorn on **port 8080**, non-root user, HEALTHCHECK |
| CI tool | **Harness CI** with **Harness Cloud** build infrastructure (no own server) |
| Pipeline file | `.harness/library-management-ci.yaml` (stored in Git) |
| Image | `hemashreems/library-management-app` with tags `latest` and the short commit SHA |
| GitHub repo | `hemashreems-1126/library-management-system` |

---

## 1. Project structure

```
library-management-system/
├── app/
│   ├── __init__.py          # Flask routes (web pages, /health, /api/books)
│   ├── library.py           # Business logic: Library and Book classes (no Flask)
│   ├── main.py              # Entry point (python -m app.main / gunicorn app.main:app)
│   ├── templates/index.html # The web page: stats, add-book form, books table
│   └── static/style.css
├── tests/
│   ├── test_library.py      # Unit tests for the logic
│   └── test_web.py          # Tests for pages and endpoints (Flask test client)
├── .harness/
│   ├── library-management-ci.yaml        # ⭐ The Harness pipeline
│   └── triggers/                          # Reference YAML for the two triggers
│       ├── pr-trigger.yaml
│       └── push-main-trigger.yaml
├── docs/
│   ├── STEP_BY_STEP_GUIDE.md             # ⭐ Full walkthrough (GitHub → Harness → Docker)
│   └── VIVA_AND_EXPLANATION.md           # Explanation to give the teacher + viva Q&A
├── Dockerfile               # Multi-stage build
├── .dockerignore
├── .gitignore
├── requirements.txt         # Runtime packages (go into the image)
├── requirements-dev.txt     # + pytest (used only by the pipeline)
└── pytest.ini
```

## 2. App features

| URL | What it does |
|---|---|
| `GET /` | Web page: stats (total / available / issued), **Add Book** form, books **table** with search |
| `POST /books` | Add a book (title + author) |
| `POST /books/<id>/issue` | Issue a book to a member |
| `POST /books/<id>/return` | Return an issued book |
| `POST /books/<id>/delete` | Delete a book (only if it is not issued) |
| `GET /health` | `{"status": "UP", "version": "1.0.0"}`, used by Docker HEALTHCHECK |
| `GET /api/books` | All books as JSON |

Data is kept **in memory** (it resets when the app restarts). That keeps the project simple; a
real system would use a database.

## 3. Run locally on Windows (before pushing)

Open the folder in **VS Code** → *Terminal → New Terminal* (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\activate            # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements-dev.txt
pytest                            # expect: 24 passed
python -m app.main                # open http://localhost:8080   (Ctrl+C to stop)
```

Optional: build and run the image yourself with Docker Desktop:

```powershell
docker build -t library-management-app:local .
docker run -d -p 8080:8080 --name library-local library-management-app:local
```

## 4. How the pipeline works

**Stage 1: Build and Test** (every run: PRs and main)
1. Harness starts a fresh Linux VM on **Harness Cloud** and **clones** the repo using the GitHub connector.
2. **Install Dependencies**: in a `python:3.12-slim` container, creates a venv and runs `pip install -r requirements-dev.txt`.
3. **Run Unit Tests**: `pytest --junitxml=reports/junit.xml`. The step's **Report Paths** setting
   publishes the XML, so the results appear in the **Tests** tab of the execution.
4. If any test fails, the step fails, the stage fails, and the pipeline stops (status = Failed).

**Stage 2: Docker Build and Push** (only on main, only after tests pass)
- Conditional execution:
  `pipelineStatus: Success` **and** `<+codebase.build.type> != "PR" && <+codebase.branch> == "main"`.
  (For PR builds `<+codebase.branch>` is the PR's *target* branch, so the extra `!= "PR"` check makes sure PRs never push images.)
- The **Build and Push an image to Docker Registry** step builds the `Dockerfile` and pushes
  `hemashreems/library-management-app:latest` and `:<short commit SHA>` using the Docker Hub connector.

**Triggers** (created in the Harness UI)
| Trigger | GitHub event | Runs |
|---|---|---|
| `PR to main - run tests` | Pull request opened / updated / reopened, target = main | Stage 1 only (Stage 2 is skipped) |
| `Push to main - test and push image` | Push to main (e.g. merging a PR) | Stage 1 + Stage 2 |

**Secrets**: the GitHub personal access token and Docker Hub access token are stored as
**Harness secrets** (`github_pat`, `dockerhub_token`) and referenced only by the connectors.
**No password or token is anywhere in this repository.**

## 5. Setup (summary)

The full walkthrough with every click is in **[docs/STEP_BY_STEP_GUIDE.md](docs/STEP_BY_STEP_GUIDE.md)**.

1. Push this code to GitHub repo `library-management-system` (branch `main`).
2. In Harness: create project **ID `library_management`** (org `default`).
3. Create secrets `github_pat` and `dockerhub_token`.
4. Create connectors **`github_connector`** (GitHub, with API access) and **`dockerhub_connector`** (Docker Registry).
5. Pipelines → *Import From Git* → `.harness/library-management-ci.yaml`.
6. Create the two triggers.
7. Run on `main` → check the Tests tab → check Docker Hub for the two tags.

> These IDs must match exactly what is in the YAML: `default`, `library_management`,
> `library_management_ci`, `github_connector`, `dockerhub_connector`.
> To use a different Docker Hub account, change only the `repo:` line in the pipeline YAML.

## 6. Screenshots for the report

| # | Screenshot | Where |
|---|---|---|
| 1 | Project open in VS Code with the folder tree and `pytest` showing **24 passed** | VS Code |
| 2 | The app running locally at `localhost:8080` | Browser |
| 3 | GitHub repo page showing the files (including `.harness/`) | GitHub |
| 4 | Harness project overview | Harness |
| 5 | Secrets list showing `github_pat` and `dockerhub_token` (values hidden) | Harness → Project Settings → Secrets |
| 6 | GitHub connector **connectivity test: Success** | Harness → Connectors |
| 7 | Docker Hub connector **connectivity test: Success** | Harness → Connectors |
| 8 | Pipeline Studio (visual view) showing both stages | Harness → Pipeline |
| 9 | Pipeline YAML view (or the file on GitHub, showing it is stored in Git) | Harness / GitHub |
| 10 | Stage 2 **Advanced → Conditional Execution** settings | Harness → Pipeline Studio |
| 11 | Triggers list with both triggers enabled | Harness → Triggers |
| 12 | GitHub **Settings → Webhooks** showing the Harness webhook with a green tick | GitHub |
| 13 | Successful run on main: both stages green | Harness → Executions |
| 14 | **Tests tab**: 24 tests passed | Harness → Execution → Tests |
| 15 | Logs of the **Build and Push** step showing the push | Harness → Execution |
| 16 | Docker Hub repo **Tags** page showing `latest` + commit-SHA tag | Docker Hub |
| 17 | Branch protection rule for `main` | GitHub → Settings → Branches |
| 18 | A PR with the Harness check **passing**, and the PR run where Stage 2 is **skipped** | GitHub + Harness |
| 19 | A PR with the check **failing** (merge blocked) + Harness Tests tab showing the failed test | GitHub + Harness |
| 20 | The same PR after the fix: green → merged | GitHub |
| 21 | Execution history list showing PR runs and main runs | Harness → Executions |
| 22 | `docker pull` + `docker run` + `docker ps` (status **healthy**) | PowerShell |
| 23 | App opened from the container at `localhost:8080`, showing the new version | Browser |
| 24 | GitHub **Network graph** / list of merged PRs (team-workflow evidence) | GitHub → Insights → Network |

## 7. Security notes
- Tokens live only in Harness Secret Manager; connectors reference them by ID.
- `.gitignore` blocks `.env` and token files; `.dockerignore` keeps tests, docs and git history out of the image.
- The container runs as a non-root user (`appuser`).
- Use tokens with only the scopes needed (Docker Hub: Read & Write) and an expiry date; delete them after the assignment.
