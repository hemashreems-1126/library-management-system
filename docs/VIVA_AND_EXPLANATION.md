# Project Explanation and Viva Preparation

## A. What to tell your teacher (about 2 minutes)

> "My project is a **Library Management System** written in **Python Flask**. It has a web page with
> a form to add books and a table where books can be issued, returned, searched and deleted, plus a
> **/health** endpoint. I wrote **24 automated unit tests** with **pytest**, covering both the
> library logic and the web pages.
>
> For the end-to-end pipeline I used **Harness CI**, which we did not cover in the lab. The pipeline
> is written as **YAML and stored in my GitHub repo** in the `.harness` folder, so the pipeline is
> version-controlled like code. It runs on **Harness Cloud**, so I didn't need my own Jenkins server.
>
> I connected Harness to **GitHub** and **Docker Hub** with two **connectors**. The access tokens
> are stored as **Harness secrets**, so no password is in my code.
>
> The pipeline has **two stages**. **Stage 1, Build and Test**, clones the code, installs the
> dependencies, runs pytest and publishes a **JUnit report**, which shows in Harness's Tests tab.
> **Stage 2, Docker Build and Push**, builds a Docker image from my **multi-stage Dockerfile** and
> pushes it to Docker Hub with two tags: **latest** and the **commit SHA**. Stage 2 runs **only on
> the main branch and only if the tests passed**.
>
> I set up two **triggers**. When I open a **pull request**, Harness only runs the tests and shows a
> ✔ or ✘ on the PR. When the PR is **merged into main**, the full pipeline runs and a new image is
> pushed.
>
> To simulate teamwork I **protected the main branch**, worked on **feature branches** and merged
> through **pull requests**. I also **broke the code on purpose** in one PR: the tests failed, the
> merge was blocked and no image was pushed. After fixing it, the PR went green and I merged it.
>
> Finally, I **pulled the image from Docker Hub** on my laptop, ran it with Docker Desktop on port
> **8080**, and the app opened in the browser. So the flow is: **code → PR → automated tests →
> merge → Docker image → Docker Hub → runs anywhere**."

### The flow in one line
`git push (feature)` → **PR** → Harness runs tests → ✔ → **merge to main** → Harness runs tests again →
**docker build** → **docker push** (`latest` + SHA) → `docker pull` + `docker run` on any machine.

### Why Harness? (the "new tool" part)
- **SaaS / managed**: no Jenkins server to install, patch or keep running; builds run on fresh Harness Cloud VMs.
- **Pipeline-as-code** in YAML stored in Git, plus a visual **Pipeline Studio** that shows the same pipeline.
- **Built-in steps** ("Build and Push to Docker Registry"), so no Docker plugin or `docker login` scripts.
- **Connectors + Secret Manager** keep credentials out of the code.
- **Test Intelligence / Tests tab** shows test results nicely from JUnit XML.
- **Conditional execution** (run Stage 2 only on main) is a simple setting.

---

## B. Likely viva questions with short answers

### CI/CD basics
**1. What is CI?**
Continuous Integration: every change is merged often into a shared branch, and each change is
**automatically built and tested**, so bugs are caught early.

**2. What is CD?**
Continuous **Delivery**: every change that passes CI produces a **release-ready artifact** (here a
Docker image on Docker Hub). Continuous **Deployment** goes one step further and automatically puts it
into production. My project does CI + Continuous Delivery up to Docker Hub.

**3. What is a pipeline? Stage? Step?**
A pipeline is the automated sequence of work. It is split into **stages** (big phases: *Build and
Test*, *Docker Build and Push*), and each stage has **steps** (single tasks: install deps, run
tests, build-and-push).

**4. What triggers your pipeline?**
GitHub **webhooks**. When I open or update a PR, or push to main, GitHub sends an HTTP message to
Harness, and the matching **trigger** starts the pipeline.

**5. What is a pull request and why use it?**
A request to merge a feature branch into main. It allows **code review** and **automated checks**
before code reaches main. With branch protection, a failing check **blocks the merge**.

### Harness
**6. Harness vs Jenkins?**
| | Jenkins | Harness CI |
|---|---|---|
| Hosting | You install and maintain the server | SaaS; builds can run on Harness Cloud |
| Pipeline | Jenkinsfile (Groovy) | YAML + visual studio |
| Extras | Plugins for almost everything (must manage versions) | Built-in steps (Docker build/push, test reports) |
| Secrets | Credentials plugin | Built-in Secret Manager + connectors |
| Cost | Free, open source (you pay for servers and time) | Free tier with monthly cloud build credits, paid plans |

**7. What is a connector?**
A saved, reusable connection from Harness to an outside system (GitHub, Docker Hub). It holds the
URL and *refers* to a secret for authentication.

**8. What is Harness Cloud?**
Harness-managed build machines. Each stage gets a **fresh, temporary VM**, which is why Stage 2 clones
the code again.

**9. Where are your passwords?**
Nowhere in the code. The GitHub PAT and Docker Hub access token are **Harness secrets**
(`github_pat`, `dockerhub_token`); connectors reference them by ID. I used **access tokens**, not
account passwords, because they can be limited in scope, given an expiry date, and revoked.

**10. How do test results show in Harness?**
pytest writes **JUnit XML** (`--junitxml=reports/junit.xml`); the Run step's **Report Paths**
publishes that file, and Harness shows it in the **Tests** tab.

**11. Why is the pipeline YAML in the repo?**
*Pipeline-as-code*: the pipeline is versioned, reviewed in PRs and can be restored, like application code.

### Docker
**12. Docker image vs container?**
An **image** is a read-only **template** (app + Python + libraries), like a class. A **container** is
a **running instance** of that image, like an object. One image can start many containers.

**13. What is a Dockerfile?**
A text file with instructions to build an image (`FROM`, `COPY`, `RUN`, `CMD`, …).

**14. Why multi-stage?**
Stage 1 installs packages; stage 2 starts from a clean base and copies only the finished virtual
environment and app code. The final image is **smaller and has less attack surface** (no build
leftovers, no tests).

**15. What does `-p 8080:8080` mean?**
Maps **host port 8080** (my laptop) to **container port 8080** (where gunicorn listens).

**16. What are `.dockerignore` and `.gitignore`?**
`.gitignore` keeps files out of Git (venv, reports, secrets). `.dockerignore` keeps files out of the
image build context (tests, docs, `.git`), so builds are faster and images are cleaner.

**17. Why two tags, `latest` and the commit SHA?**
`latest` always points to the newest build (easy to pull). The **SHA tag is unique and never
changes**, so I can trace an image to the exact commit and **roll back** to any old version.

**18. What is Docker Hub?**
A public **container registry**, a store for Docker images (like GitHub, but for images).

**19. What is the HEALTHCHECK / /health endpoint for?**
Docker calls `/health` every 30 s; if it fails, the container is marked **unhealthy**. Monitoring
tools and load balancers use the same endpoint to know whether the app is alive.

### Design decisions
**20. Why push the Docker image only from main?**
Main is the **reviewed, tested, official** code. PR branches are unfinished work; pushing their images
would fill Docker Hub with untested images and `latest` could point to broken code. PRs only need
the **tests** to give feedback.

**21. How do you make Stage 2 run only on main?**
Stage **conditional execution**: run only if the pipeline has succeeded so far **and**
`<+codebase.build.type> != "PR" && <+codebase.branch> == "main"`. The `!= "PR"` part is needed
because, for PR builds, Harness sets `codebase.branch` to the PR's *target* branch (main).

**22. What happens when a test fails?**
pytest returns a non-zero exit code → the Run step **fails** → Stage 1 fails → the pipeline status
is **Failed** → Stage 2 is **skipped**, so **no image is built or pushed**. Harness sends a ✘ status to
the GitHub PR and branch protection **blocks the merge**. The developer reads the failed test in the
Tests tab, fixes the code and pushes again; the PR re-runs automatically.

**23. Why test before building the image?**
**Fail fast**: tests are quick and cheap; building and pushing images is slower. There's no point
shipping an image of broken code.

**24. Why is the data lost when the container restarts?**
Books are stored **in memory** to keep the project simple. A real system would use a database
(e.g. PostgreSQL) or a Docker **volume**.

**25. Why gunicorn instead of `python app.py` in Docker?**
Flask's built-in server is for development only. **gunicorn** is a production WSGI server. I use one
worker because the data is in memory (several workers would each have their own copy).

**26. Unit test vs integration test? What did you write?**
Unit tests check small pieces in isolation (`test_library.py` tests the `Library` class directly).
`test_web.py` uses Flask's **test client** to send HTTP requests to the routes, which is a light
integration test of the web layer.

**27. What would you add next?**
Deploy stage (e.g. to Kubernetes or a cloud service), code coverage, linting (flake8),
image vulnerability scanning, a database, and Slack/email notifications on failure.
