# PipelineHub Project
A self-hosted CI/CD dashboard with React, FastAPI, PostgreSQL, Docker Compose and GitHub Actions.

## Quick start
1. `cp .env.example .env` (PowerShell: `Copy-Item .env.example .env`).
2. Edit `.env`: set a unique `POSTGRES_PASSWORD`, `JWT_SECRET` (32+ random characters), `BOOTSTRAP_ADMIN_PASSWORD`, and optionally `GITHUB_TOKEN`. Compose derives the database connection URL from the Postgres settings.
3. `docker compose up --build -d`
4. Open http://localhost:8080 and sign in with `BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD`.

API health: http://localhost:8000/api/health (API port is bound to localhost only).
Stop: `docker compose down`. Delete DB data: `docker compose down -v` (destructive).

## GitHub integration
Create a fine-grained PAT. Grant repository access and Metadata: read, Actions: read. To trigger workflows, also grant Actions: read/write. Put it in `.env` as `GITHUB_TOKEN`, optionally set `GITHUB_OWNER`, then run `docker compose up -d --force-recreate api`. Token remains server-side; it is never exposed to the browser.

Dashboard supports repository listing, recent workflow runs, and manual `workflow_dispatch`. The target workflow must define `workflow_dispatch` on its default branch.

## CI and Amazon ECR
`.github/workflows/pipelinehub-ci.yml` runs backend lint/tests and a frontend build on pushes and pull requests to `main`. It builds the backend Docker image and fails on Trivy CRITICAL or HIGH vulnerabilities. On pushes to `main`, after the scan passes, it publishes the image to Amazon ECR with both the commit SHA and `latest` tags.

Configure these GitHub Actions settings before pushing to `main`:
- Secret `AWS_ACCESS_KEY_ID`: access key ID for a dedicated IAM user with ECR push permissions.
- Secret `AWS_SECRET_ACCESS_KEY`: secret access key for that IAM user.
- Variable `AWS_REGION`: AWS region containing the ECR repository.
- Variable `ECR_REPOSITORY`: existing ECR repository name.

Grant the IAM user permission to authenticate to ECR and push image layers and image manifests. OIDC is preferable because it avoids long-lived credentials; if using access keys, never commit them, restrict the IAM user's permissions, and rotate or disable the keys regularly.

## Install pipeline in your application repository
Copy `templates/application-ci.yml` to `.github/workflows/ci.yml`. It runs lint, tests, application compile, Docker build, Trivy vulnerability scan, and publishes to GHCR on pushes to `main`. The template assumes Python requirements files and a Dockerfile; adjust it for your app. GitHub Actions `GITHUB_TOKEN` is used for GHCR publishing.

## Cloud deployment
Use an Ubuntu VPS with Docker Engine and Compose plugin. Clone the project, create a production `.env` with unique secrets, set `FRONTEND_PORT=80`, then `docker compose up --build -d`. Put Caddy/Traefik or a cloud load balancer in front for HTTPS. Do not expose ports 8000, 5432 or 6379 publicly. Back up the `postgres_data` volume. Rotate the GitHub token and use least privilege.

## API
`POST /api/auth/login`, `GET /api/auth/me`, `GET /api/health`, `GET /api/github/repos`, `GET /api/github/repos/{owner}/{repo}/runs`, `POST /api/github/repos/{owner}/{repo}/dispatch`, `GET /api/audit`. API docs: http://localhost:8000/docs.

## Security
Change all secrets, keep `.env` out of Git, enable HTTPS in production, restrict PAT scope, back up Postgres. This starter has single-admin style authentication; add MFA/SSO and role-based authorization before multi-user enterprise use. Trivy detects vulnerabilities; it does not remediate them.
