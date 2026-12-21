# Azure Cloud Notes — Cloud-Native Task Management Platform

![CI](https://github.com/Azzabi904/azure-cloud-notes/actions/workflows/ci.yml/badge.svg)

A small task manager (create, list, update, complete, delete) built to practise the full lifecycle of a cloud application: local development, containerization, database integration, CI/CD, and deployment on Microsoft Azure.

## Architecture

```mermaid
flowchart LR
    U[User / Browser] -->|HTML/JS| F[Frontend<br/>Static Web Apps]
    U -->|REST / JSON| A[API FastAPI<br/>Container Apps]
    A -->|SQL| D[(PostgreSQL)]
    R[Container Registry] -.->|image| A
    K[Key Vault] -.->|secrets| A
    A -.->|logs| M[App Insights]
```

Details: [docs/architecture.md](docs/architecture.md)

## Tech stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, psycopg |
| Frontend | HTML, CSS, JavaScript (fetch API) |
| Database | PostgreSQL 17 |
| Containers | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Cloud (planned) | Azure Container Apps, Static Web Apps, Container Registry, PostgreSQL, Key Vault, Monitor |
| IaC (planned) | Terraform |

## Project status

| Phase | Content | Status |
|---|---|---|
| 1 | Local app (FastAPI CRUD + frontend) | ✅ Done |
| 2 | Backend containerized with Docker | ✅ Done |
| 3 | Deployment on Azure | ⏳ Planned |
| 4 | PostgreSQL (local with Docker Compose) | ✅ Done locally |
| 5 | CI with GitHub Actions (build + tests) | ✅ CI done, CD to Azure planned |
| 6 | Security & monitoring | ⏳ Planned |

## Run locally

Requirements: Docker Desktop, Python 3.

```bash
# API + PostgreSQL
docker compose up -d --build

# Frontend (in another terminal)
cd frontend
python -m http.server 5500
```

- Frontend: http://127.0.0.1:5500
- API docs (Swagger): http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Stop everything: `docker compose down` (data is kept in the `pgdata` volume; add `-v` to delete it).

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service status and environment |
| GET | `/tasks` | List all tasks |
| POST | `/tasks` | Create a task `{"title": "...", "completed": false}` |
| PUT | `/tasks/{id}` | Update a task (title, completed) |
| DELETE | `/tasks/{id}` | Delete a task (404 if not found) |

## Project structure

```
azure-cloud-notes/
├── backend/
│   ├── app.py              # FastAPI app + SQL queries
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── docs/
│   └── architecture.md
├── terraform/              # planned (Phase 3+)
├── .github/workflows/
│   └── ci.yml              # build + API tests on every push
└── compose.yaml            # API + PostgreSQL
```

## CI

On every push to `main`, GitHub Actions:
1. builds the API image and starts API + PostgreSQL with Docker Compose,
2. checks `/health`,
3. creates a task and verifies it is stored,
4. prints API logs on failure and cleans up.

## Problems solved

| Problem | Cause | Fix |
|---|---|---|
| Docker engine would not start | Windows hypervisor disabled (`hypervisorlaunchtype Off`) | Enabled Virtual Machine Platform + `bcdedit /set hypervisorlaunchtype auto` |
| Container exited on startup | `NameError: os` not imported | Added `import os`; diagnosed with `docker logs` |
| XSS risk in the frontend | Task titles inserted with `innerHTML` | Use `textContent` for user data |
