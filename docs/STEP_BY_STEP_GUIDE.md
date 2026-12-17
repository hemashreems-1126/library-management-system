# Step-by-Step Guide: Library Management System + Harness CI

Do the steps in order. Each step ends with a ✅ check so you know it worked before moving on.
📸 marks a screenshot to take for your report.

**Your values (used everywhere below)**

| Thing | Value |
|---|---|
| GitHub username | `hemashreems-1126` |
| GitHub repo | `library-management-system` |
| Docker Hub username | `hemashreems` |
| Docker Hub image | `hemashreems/library-management-app` |
| Harness org ID | `default` |
| Harness project ID | `library_management` |
| Harness pipeline ID | `library_management_ci` |
| Harness connectors | `github_connector`, `dockerhub_connector` |
| Harness secrets | `github_pat`, `dockerhub_token` |

> If you push to a friend's Docker Hub account instead, the access token must come from *their*
> account, and you change the `repo:` line in `.harness/library-management-ci.yaml`. Using your own
> account (`hemashreems`) is simpler and safer.

---

## Step 0: Install the tools (one time)

1. **Git for Windows**: https://git-scm.com/download/win (keep the defaults).
2. **VS Code**: https://code.visualstudio.com
3. **Python 3.12**: https://www.python.org/downloads/ (tick **"Add python.exe to PATH"**).
4. **Docker Desktop**: https://www.docker.com/products/docker-desktop/ (needed for Step 8).

Tell Git who you are (PowerShell, once):
```powershell
git config --global user.name "Hemashree Srinivas"
git config --global user.email "your-github-email@example.com"
```

---

## Step 1: Create the GitHub repo and push the code from VS Code

### 1a. Test the project on your laptop first
1. Unzip `library-management-system.zip` to e.g. `C:\Projects\library-management-system`.
2. VS Code → **File → Open Folder** → pick that folder.
3. **Terminal → New Terminal** and run:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements-dev.txt
   pytest
   ```
   If PowerShell says *"running scripts is disabled"*, run
   `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, answer `Y`, and try again.
4. ✅ You see **`24 passed`**. 📸 *(Screenshot 1)*
5. Run the app: `python -m app.main` → open http://localhost:8080 → add a book, issue it, return it.
   📸 *(Screenshot 2)*. Press **Ctrl+C** to stop.

### 1b. Create the empty repo on GitHub
1. https://github.com/new
2. Repository name: **`library-management-system`**, choose **Public**.
3. **Do NOT** tick "Add a README", ".gitignore" or "license" (the project already has them).
4. Click **Create repository**.

### 1c. Push the code
In the VS Code terminal (inside the project folder):
```powershell
git init
git add .
git commit -m "Initial commit: Library Management System with Harness CI pipeline"
git branch -M main
git remote add origin https://github.com/hemashreems-1126/library-management-system.git
git push -u origin main
```
A browser window may ask you to sign in to GitHub; approve it.

✅ Refresh the repo page. You should see `app/`, `tests/`, `.harness/`, `Dockerfile`, `README.md`.
Check that **`.venv` is NOT there** (it's ignored). 📸 *(Screenshot 3)*

> **"Shared repo"**: the assignment says *shared* GitHub repo. Working alone, you can still show this by
> going to **Settings → Collaborators → Add people** and adding a classmate or your teacher (optional).

---

## Step 2: Harness account, project, secrets and connectors

### 2a. Sign up and create the project
1. Go to https://app.harness.io/auth/#/signup and sign up (the **GitHub** sign-in option is easiest).
2. When asked which module, choose **Continuous Integration**. Skip any "get started" wizard.
3. Left menu → **Projects** → **+ New Project**.
   - Name: `Library Management`
   - Click the ✏️ pencil next to **ID** and set it to exactly **`library_management`**
   - Organization: **default**
4. **Save and Continue** → choose the **Continuous Integration** module → finish. 📸 *(Screenshot 4)*

> ⚠️ **Credit-card check**: Harness Cloud (their hosted build machines) asks free-plan accounts to
> verify a credit card before the first build. This is anti-abuse; the free monthly build credits
> are enough for this assignment. If you can't add a card, see **Appendix A** at the bottom.

### 2b. Create a GitHub Personal Access Token (PAT)
1. GitHub → your avatar → **Settings** → **Developer settings** → **Personal access tokens** →
   **Tokens (classic)** → **Generate new token (classic)**.
2. Note: `harness-ci`, Expiration: **30 days** (or 60).
3. Tick the scopes **`repo`**, **`admin:repo_hook`**, **`user`**.
4. **Generate token** → **copy it now** (GitHub shows it only once). Don't paste it anywhere except Harness.

### 2c. Create a Docker Hub access token
1. https://hub.docker.com → sign in as `hemashreems` → avatar → **Account settings** →
   **Personal access tokens** → **Generate new token**.
2. Description: `harness-ci`, Expiration: 30 days, Access permissions: **Read & Write**.
3. **Generate** → **copy it**.

### 2d. Store both tokens as Harness secrets
Inside your project: **Project Settings** (left menu) → **Secrets** → **+ New Secret** → **Text**.

| Secret Name | ID (check it matches) | Secret Value |
|---|---|---|
| `github_pat` | `github_pat` | the GitHub token |
| `dockerhub_token` | `dockerhub_token` | the Docker Hub token |

Keep **Secrets Manager = Harness Built-in Secret Manager**. Save each one.
✅ Both secrets are listed (values are hidden). 📸 *(Screenshot 5)*

### 2e. GitHub connector
**Project Settings → Connectors → + New Connector → GitHub**

| Screen | Field | Value |
|---|---|---|
| Overview | Name | `github_connector` (check the ID is `github_connector`) |
| Details | URL Type | **Account** |
| | Connection Type | **HTTP** |
| | GitHub Account URL | `https://github.com/hemashreems-1126` |
| | Test Repository | `library-management-system` |
| Credentials | Username | `hemashreems-1126` |
| | Personal Access Token | select secret **`github_pat`** |
| | ☑ **Enable API access** | ✔ ticked → Personal Access Token → **`github_pat`** |
| Connect to provider | | **Connect through Harness Platform** |

**Save and Continue** → wait for the test.
✅ **Connection test: Success**. 📸 *(Screenshot 6)*

> **Enable API access** matters: it lets Harness create the webhook for your triggers and send the
> ✔/✘ status back to your pull requests.

### 2f. Docker Hub connector
**+ New Connector → Docker Registry**

| Field | Value |
|---|---|
| Name | `dockerhub_connector` (ID `dockerhub_connector`) |
| Docker Registry URL | `https://index.docker.io/v2/` |
| Provider Type | **DockerHub** |
| Authentication | **Username and Password** |
| Username | `hemashreems` |
| Password | select secret **`dockerhub_token`** |
| Connect to provider | **Connect through Harness Platform** |

✅ **Connection test: Success**. 📸 *(Screenshot 7)*

---

## Step 3: Import the pipeline from the YAML in your repo

1. Left menu → **Pipelines** → click the small ▾ arrow next to **+ Create a Pipeline** → **Import From Git**.
2. Fill in:
   - Name: **`library-management-ci`** (ID must become `library_management_ci`)
   - Git Connector: **`github_connector`**
   - Repository: **`library-management-system`**
   - Git Branch: **`main`**
   - YAML Path: **`.harness/library-management-ci.yaml`**
3. Click **Import**.
4. Open the pipeline. ✅ You see two stages: **Build and Test → Docker Build and Push**.
   📸 *(Screenshot 8: visual view)*, click **YAML** at the top 📸 *(Screenshot 9)*.
5. Click the **Docker Build and Push** stage → **Advanced** tab → **Conditional Execution**.
   You'll see "Execute this stage if the pipeline execution is successful thus far" and the
   condition `<+codebase.build.type> != "PR" && <+codebase.branch> == "main"`. 📸 *(Screenshot 10)*

**If the import fails** with an identifier error, it almost always means a project or connector ID
is different from the YAML. Check Step 2 IDs.
**Plan B:** **+ Create a Pipeline** → name `library-management-ci` → **Inline** → **Start** → switch to
**YAML** → **Edit YAML** → paste the whole file → **Save**. (Inline means the pipeline is stored in
Harness, not Git. Import is better for the assignment because the pipeline is "pipeline-as-code".)

> Because the pipeline is *remote* (stored in Git), if you edit it in Harness and click **Save**, Harness
> commits the change to GitHub for you. Do a `git pull` in VS Code afterwards.

---

## Step 4: Set up the triggers

Open the pipeline → **Triggers** tab (top right) → **+ New Trigger** → **GitHub**.

### Trigger 1: Pull requests (tests only)
**Configuration**
- Name: `PR to main - run tests`
- Connector: `github_connector`, Repository Name: `library-management-system`
- Event: **Pull Request**
- Actions: **Open**, **Reopen**, **Synchronize** (*Synchronize = new commits pushed to the PR*)
- ☑ Auto-abort previous execution (optional)

**Conditions**
- Target Branch → **Equals** → `main`

**Pipeline Input**
- Pipeline Reference Branch: leave **`<+trigger.branch>`**
- Build Type: **Git Pull Request**, PR Number: `<+trigger.prNumber>` (filled in automatically)

**Create Trigger**.

### Trigger 2: Pushes to main (tests + Docker)
**+ New Trigger → GitHub**
- Name: `Push to main - test and push image`
- Connector / repo: same as above
- Event: **Push**
- Conditions: Branch Name → **Equals** → `main`
- Pipeline Input: Build Type **Git Branch**, Branch Name `<+trigger.branch>`
- **Create Trigger**.

✅ Both triggers show **Enabled**. 📸 *(Screenshot 11)*
✅ On GitHub: repo → **Settings → Webhooks** → a webhook pointing to `app.harness.io` exists. 📸 *(Screenshot 12)*

> Ready-made YAML for both triggers is in `.harness/triggers/`. In the trigger editor you can switch
> to **YAML** view and paste it instead of clicking through the form.
> (Harness doesn't load triggers from Git by itself; they are only stored there as reference.)

---

## Step 5: Run the pipeline and check the results

1. Pipeline → **Run** → Build Type **Git Branch** → Branch Name **`main`** → **Run Pipeline**.
2. Watch the execution graph. Click each step to see live logs.
   - The first run takes a few minutes (VM start + image pulls).
3. ✅ **Build and Test** goes green, then **Docker Build and Push** goes green. 📸 *(Screenshot 13)*
4. Click the **Tests** tab → ✅ **24 tests, 24 passed**. 📸 *(Screenshot 14)*
5. Click the **Build and Push to Docker Hub** step → logs end with the push of both tags. 📸 *(Screenshot 15)*
6. Docker Hub → **Repositories** → `library-management-app` → **Tags**.
   ✅ You see **`latest`** and a 7-character tag like **`a1b2c3d`** (your commit SHA). 📸 *(Screenshot 16)*
   The repo is created automatically on first push; if it's private, set it public in its Settings
   so your teacher can see it.

---

## Step 6: Simulate a team workflow (feature branches + PRs)

### 6a. Protect main (so nobody can push to it directly)
GitHub repo → **Settings → Branches → Add classic branch protection rule**
(or **Add branch ruleset**; either is fine)
- Branch name pattern: `main`
- ☑ **Require a pull request before merging**. Set *required approvals* to **0** (you can't approve your own PR when working alone).
- ☑ **Require status checks to pass before merging**. The Harness check appears in the search box **after the first PR run**; come back after 6b and select it.
- **Create**. 📸 *(Screenshot 17)*

### 6b. Feature 1: a statistics API
In VS Code:
```powershell
git checkout main
git pull
git checkout -b feature/stats-api
```
Edit `app/__init__.py`: just above `return app`, add:
```python
    @app.get("/api/stats")
    def api_stats():
        return jsonify(library.stats())
```
Add this test at the end of `tests/test_web.py`:
```python
def test_api_stats_counts_books(client):
    add(client)
    data = client.get("/api/stats").get_json()
    assert data == {"total": 1, "issued": 0, "available": 1}
```
Check locally, then push:
```powershell
pytest                                   # 25 passed
git add .
git commit -m "Add /api/stats endpoint with test"
git push -u origin feature/stats-api
```
On GitHub click **Compare & pull request** → base: **main** ← compare: **feature/stats-api** →
write a short description → **Create pull request**.

✅ In Harness a new execution starts (the PR trigger). Only **Build and Test** runs; **Docker Build and Push**
shows as **Skipped**, which is correct because this is a PR. 📸
✅ The PR page shows the Harness check with a green tick. 📸 *(Screenshot 18)*

Click **Merge pull request** → **Confirm merge** → **Delete branch**.
✅ A new Harness execution starts (the push trigger) and runs **both stages**, and Docker Hub gets a new SHA tag.

Back in VS Code:
```powershell
git checkout main
git pull
```

### 6c. Feature 2: version 1.1.0 (you'll see this in Docker in Step 8)
```powershell
git checkout -b feature/version-1.1
```
In `app/__init__.py` change `"1.0.0"` to `"1.1.0"` in the `APP_VERSION` line.
Add to `tests/test_web.py`:
```python
def test_health_reports_version(client):
    assert client.get("/health").get_json()["version"] == "1.1.0"
```
```powershell
pytest
git add .
git commit -m "Bump version to 1.1.0"
git push -u origin feature/version-1.1
```
Open a PR → wait for green → merge → `git checkout main` → `git pull`.

> Now go back to **Settings → Branches**, edit the rule, and under **Require status checks** select
> the Harness check that now appears. From now on a red check **blocks** the merge button.

---

## Step 7: Show a failing build on purpose, then fix it

```powershell
git checkout -b bugfix/return-book
```
Introduce a bug in `app/library.py`: in `return_book`, **comment out** the line that frees the book:
```python
        # book.issued_to = None      <- bug: book stays "issued" after return
```
Push it **without** running the tests (pretending you forgot):
```powershell
git add .
git commit -m "Refactor return_book"
git push -u origin bugfix/return-book
```
Open a PR to main.

✅ Harness: **Run Unit Tests** fails (red) and the pipeline status is **Failed**.
✅ **Tests** tab: `test_return_book_makes_it_available_again` and `test_issue_and_return_through_web`
are shown as **failed** with the assertion message.
✅ GitHub PR: the check is red ✘ and **Merging is blocked**. 📸 *(Screenshot 19)*
✅ Nothing was pushed to Docker Hub. The broken code never became an image.

**Fix it:** remove the `#` so the line is `book.issued_to = None` again, then:
```powershell
pytest                       # all pass locally
git add .
git commit -m "Fix return_book: mark book as available again"
git push
```
✅ The same PR re-runs automatically (the **Synchronize** action) → green → **Merge**. 📸 *(Screenshot 20)*
✅ Main pipeline runs both stages and pushes a new image.
✅ Harness **Executions** list now shows a history of PR and main runs, including the failed one. 📸 *(Screenshot 21)*

> If your teacher wants the "break a **test**" version instead: change an expected value in a test
> (e.g. `assert book.id == 2` in `test_add_book_assigns_id_and_is_available`). Same flow.

---

## Step 8: Pull and run the image on your laptop

1. Start **Docker Desktop** and wait until it says *Engine running*.
2. PowerShell:
   ```powershell
   docker pull hemashreems/library-management-app:latest
   docker run -d -p 8080:8080 --name library-app hemashreems/library-management-app:latest
   docker ps
   ```
   Wait ~15 seconds and run `docker ps` again. ✅ STATUS shows **`(healthy)`**. 📸 *(Screenshot 22)*
3. Open **http://localhost:8080**. ✅ The app loads and the header shows **v1.1.0** (proof the image
   came from your latest merged code). Try adding, issuing and returning a book. 📸 *(Screenshot 23)*
4. Also open http://localhost:8080/health.
5. Useful extra commands:
   ```powershell
   docker logs library-app                    # app logs
   docker images                              # list images on your laptop
   docker stop library-app                    # stop the container
   docker rm library-app                      # delete the container (image stays)
   # run a specific version by its commit-SHA tag:
   docker run -d -p 8081:8080 --name library-old hemashreems/library-management-app:<sha-tag>
   ```
   *(If port 8080 is busy, use `-p 9090:8080` and open localhost:9090.)*

---

## Step 9: Screenshots for the report

See the full numbered table in **README.md → section 6** (24 screenshots). The must-haves are:

1. `pytest` 24 passed in VS Code
2. GitHub repo with `.harness/` folder
3. Harness secrets list (values hidden) + both connectors **Success**
4. Pipeline Studio with 2 stages + the conditional-execution setting
5. Triggers list + GitHub webhook
6. Green main run (both stages) + **Tests tab**
7. Docker Hub tags (`latest` + SHA)
8. PR with green check and Stage 2 **Skipped**
9. PR with **red** check, merge blocked, failed test in Tests tab → then fixed and merged
10. `docker ps` showing **healthy** + browser at `localhost:8080`

Tip: press **Win + Shift + S** to snip just the important part of the screen.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Build fails immediately with an account / verification message | Harness Cloud needs the free-plan credit-card verification (Step 2a), or use Appendix A |
| GitHub connector test fails | PAT is missing scopes (`repo`, `admin:repo_hook`, `user`) or expired; the URL must be `https://github.com/hemashreems-1126` with no repo name |
| Import From Git fails | Project ID must be `library_management`, org `default`, connector `github_connector` |
| Trigger doesn't fire | GitHub connector must have **Enable API access**; check GitHub → Settings → Webhooks → *Recent Deliveries* |
| `denied: requested access to the resource is denied` when pushing | Docker Hub token must be **Read & Write**, connector username must be `hemashreems`, and the `repo:` line must start with `hemashreems/` |
| Rate-limit error pulling `python:3.12-slim` | The Run steps already pull through `dockerhub_connector` (authenticated); re-run |
| Stage 2 didn't run on a manual run | Make sure you chose **Git Branch → main** (not a PR, and not another branch) |
| PowerShell blocks `activate` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `docker` not recognised | Start Docker Desktop and open a new terminal |

---

## Appendix A: No credit card? Use your laptop as the build machine

Harness also supports a **local runner** build infrastructure: a Harness **Delegate** plus the Harness
**Docker Runner** running on your own machine with Docker Desktop. Then change the `runtime:` block
in both stages from `type: Cloud` to a `Docker` infrastructure. Follow the official guide
"*Set up a local runner build infrastructure*" on developer.harness.io. It takes more setup than
Harness Cloud and your laptop must be on during builds, which is why Harness Cloud is used by default.
