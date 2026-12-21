# Architecture

## Request flow

1. The browser loads the frontend (HTML/CSS/JS).
2. The JavaScript calls the REST API with `fetch()` (JSON over HTTP).
3. The FastAPI API runs SQL queries against PostgreSQL.
4. The API returns JSON; the frontend refreshes the task list.

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Frontend
    participant A as API (FastAPI)
    participant D as PostgreSQL
    B->>F: GET / (index.html, app.js)
    B->>A: POST /tasks {"title": "..."}
    A->>D: INSERT INTO tasks ... RETURNING
    D-->>A: new row
    A-->>B: 201 Created + task JSON
```

## Current setup (local)

| Component | How it runs | Port |
|---|---|---|
| Frontend | `python -m http.server` | 5500 |
| API | Docker container (Compose service `api`) | 8000 |
| PostgreSQL | Docker container (Compose service `db`), volume `pgdata` | 5432 (internal only) |

- The API reaches the database at host `db` (Docker Compose network), not `localhost`.
- The API waits for the database healthcheck (`pg_isready`) before starting.
- Configuration comes from environment variables: `DATABASE_URL`, `APP_ENV`.

## Target setup (Azure)

| Component | Azure service | Role |
|---|---|---|
| Frontend | Azure Static Web Apps | Hosts HTML/CSS/JS |
| API | Azure Container Apps | Runs the Docker image, no Kubernetes to manage |
| Images | Azure Container Registry | Stores Docker images before deployment |
| Database | Azure Database for PostgreSQL | Persistent data |
| Secrets | Azure Key Vault + Managed Identity | Database password, no secrets in code |
| Observability | Azure Monitor + Application Insights | Logs, metrics, errors |
| Infrastructure | Terraform | Creates all resources as code |
| Deployment | GitHub Actions | Build → push to ACR → deploy to Container Apps |

## Data model

```sql
CREATE TABLE tasks (
    id        SERIAL PRIMARY KEY,
    title     TEXT NOT NULL,
    completed BOOLEAN NOT NULL DEFAULT FALSE
);
```

The table is created automatically at API startup (`CREATE TABLE IF NOT EXISTS`).

## Security notes

- SQL queries use parameters (`%s`), which prevents SQL injection.
- The frontend inserts user text with `textContent`, which prevents XSS.
- Local credentials in `compose.yaml` are for development only; on Azure they move to Key Vault.
- CORS is open (`*`) for local development; it will be restricted to the frontend URL on Azure.

## Design decisions

- **Container Apps instead of AKS**: runs containers without managing a Kubernetes cluster; enough for a single service.
- **Raw SQL with psycopg instead of an ORM**: keeps the SQL visible for learning.
- **PostgreSQL locally in Docker first**: lets database work start before cloud access is available; on Azure only `DATABASE_URL` changes.
