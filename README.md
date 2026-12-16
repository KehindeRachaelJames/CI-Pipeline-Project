# CI Pipeline Project

CI Pipeline Project is a CI/CD automation project that brings GitHub Actions, Docker, AWS ECR, and security scanning together to streamline software delivery.

It also includes a dashboard for monitoring GitHub repositories and workflow runs, and for manually triggering supported workflows.

## Key Features

- **Automated CI pipeline:** Runs on pushes and pull requests to `main`.
- **Code quality checks:** Lints and tests the backend.
- **Frontend build:** Builds the React application.
- **Docker image build:** Builds a container image for the backend.
- **Security scanning:** Uses Trivy to scan the image for vulnerabilities and block HIGH or CRITICAL findings.
- **Amazon ECR publishing:** Publishes the scanned backend image to AWS ECR on pushes to `main`, tagged with the commit SHA and `latest`.
- **GitHub integration:** Lists repositories, displays recent workflow runs, and supports dispatching workflows that enable `workflow_dispatch`.
- **Monitoring dashboard:** Provides a central view of repository and workflow activity.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| React | Frontend dashboard |
| FastAPI | Backend API |
| PostgreSQL | Application database |
| Redis | Supporting application service |
| Docker | Containerization |
| Docker Compose | Running and connecting application services |
| GitHub Actions | CI/CD automation |
| Trivy | Container vulnerability scanning |
| Amazon ECR | Docker image registry |

## CI/CD Workflow

The GitHub Actions pipeline follows these stages:

1. **Push or pull request:** A change to `main` starts the checks.
2. **Lint and test:** Ruff checks the backend and pytest runs its tests.
3. **Frontend build:** The React application is built.
4. **Docker build:** The backend image is created.
5. **Security scan:** Trivy scans the image and fails the pipeline on HIGH or CRITICAL vulnerabilities.
6. **ECR publish:** On a push to `main`, a passing image is published to Amazon ECR with the commit SHA and `latest` tags.

Pull requests run the checks, build, and scan. Publishing to ECR is limited to pushes to `main`.

## Project Structure

```text
PipelineHub/
├── .github/
│   └── workflows/
│       └── pipelinehub-ci.yml
├── backend/
├── frontend/
├── templates/
│   └── application-ci.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Git
- A GitHub account

### 1. Clone the repository

```bash
git clone https://github.com/KehindeRachaelJames/PipelineHub.git
cd PipelineHub
```

### 2. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

In Windows PowerShell, use:

```powershell
Copy-Item .env.example .env
```

Set secure values in `.env` for `POSTGRES_PASSWORD`, `JWT_SECRET` (at least 32 random characters), `BOOTSTRAP_ADMIN_PASSWORD`, and `BOOTSTRAP_ADMIN_EMAIL`. Set `GITHUB_TOKEN` if you want to use the dashboard's GitHub integration.

### 3. Start the application

```bash
docker compose up --build -d
```

Open the dashboard at <http://localhost:8080> and sign in with the bootstrap administrator credentials from `.env`. The API health endpoint is <http://localhost:8000/api/health>, and the API documentation is at <http://localhost:8000/docs>.

### 4. Stop the application

```bash
docker compose down
```

To also delete the database and Redis volumes and their data:

```bash
docker compose down -v
```

**Warning:** Removing volumes permanently deletes their stored data.

## AWS ECR Configuration

To enable automatic publishing, configure these GitHub Actions repository settings:

**Secrets**

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

**Variables**

- `AWS_REGION`
- `ECR_REPOSITORY`

The AWS IAM user associated with the access keys needs permission to authenticate to ECR and push images to the target repository. Use a dedicated, least-privilege user, keep the keys out of source control, and rotate them regularly. OIDC is a recommended alternative to long-lived access keys.

## Reusable Application CI Template

The `templates/application-ci.yml` file is a starting point for adding linting, tests, builds, Docker image scanning, and publishing to GHCR in another application repository. Adapt it to that application's language, dependencies, and Docker setup.

## Learning Outcomes

This project demonstrates:

- CI/CD automation with GitHub Actions.
- Backend linting and testing.
- Frontend production builds.
- Docker image creation and container orchestration.
- Container vulnerability scanning with Trivy.
- Publishing container images to Amazon ECR.
- Managing application configuration and secrets.
