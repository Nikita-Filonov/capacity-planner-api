# Capacity Planner API

[![CI](https://github.com/Nikita-Filonov/capacity-planner-api/actions/workflows/workflow-test.yml/badge.svg)](https://github.com/Nikita-Filonov/capacity-planner-api/actions/workflows/workflow-test.yml)
[![codecov](https://codecov.io/gh/Nikita-Filonov/capacity-planner-api/branch/main/graph/badge.svg)](https://codecov.io/gh/Nikita-Filonov/capacity-planner-api)
[![Docker pulls](https://img.shields.io/docker/pulls/nikitafilonov/capacity-planner-api)](https://hub.docker.com/r/nikitafilonov/capacity-planner-api)
[![Python](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)

If you have any questions, you can ask [@Nikita Filonov](https://t.me/sound_right)

## 🚀 Quick Start

Run **Capacity Planner** locally in just a couple of commands.

### 1. Create [.env.capacity-planner](./examples/.env.capacity-planner) in the project root

```dotenv
# API
APP_URL=http://localhost:13100
POSTGRES.PORT=5432
POSTGRES.HOST=postgres
POSTGRES.DATABASE=capacity_planner_db
POSTGRES.USERNAME=capacity_planner_user
POSTGRES.PASSWORD=capacity_planner_password

# Jira integration
# JIRA.EMAIL=you@example.com
# JIRA.API_URL=https://example.atlassian.net/
# JIRA.API_TOKEN=your-token
# JIRA.API_VERSION=3

# Panel
SERVER_URL=http://localhost:13000
API_VERSION=/api/v1
DURATION_FORMAT=m[m]s[s]
API_DATE_FORMAT=YYYY-MM-DD
API_TIME_FORMAT=HH:mm:ss
PICKER_DATE_FORMAT=dd.MM.yyyy
PICKER_TIME_FORMAT=HH:mm
```

### 2. Create [docker-compose.yaml](./examples/docker-compose.yaml)

```yaml
version: "3.9"

services:
  api:
    image: nikitafilonov/capacity-planner-api:latest
    ports: [ "13000:13000" ]
    env_file: [ .env.capacity-planner ]
    depends_on:
      migrator:
        condition: service_completed_successfully
    container_name: api

  panel:
    image: nikitafilonov/capacity-planner-panel:latest
    ports: [ "13100:13100" ]
    env_file: [ .env.capacity-planner ]
    container_name: panel

  migrator:
    image: nikitafilonov/capacity-planner-api:latest
    command: alembic upgrade head
    env_file: [ .env.capacity-planner ]
    depends_on:
      postgres:
        condition: service_healthy
    container_name: migrator

  postgres:
    image: postgres:16-alpine
    volumes: [ postgres_data:/var/lib/postgresql/data ]
    environment:
      POSTGRES_DB: capacity_planner_db
      POSTGRES_USER: capacity_planner_user
      POSTGRES_PASSWORD: capacity_planner_password
    healthcheck:
      test: [ "CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}" ]
      retries: 5
      timeout: 3s
      interval: 5s
    container_name: postgres

volumes:
  postgres_data:
```

### 3. Run the project

```shell
docker compose up -d
```

### 4. Open in your browser

- [API documentation](http://localhost:13000/docs)
- [Capacity Planner panel](http://localhost:13100)

## Project setup

Use Python 3.12 and PostgreSQL. Copy `.env.example` to `.env` and set the
database connection. Fill in the `JIRA.*` settings for Jira integration, or
remove those lines if you run without Jira.

```shell
git clone https://github.com/Nikita-Filonov/capacity-planner-api.git
cd capacity-planner-api

cp .env.example .env
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload --port 13000
```

## Apply migrations

```shell
alembic upgrade head
```

## Architecture

![Architecture](docs/architecture/architecture.png "Architecture")

See the [panel demo](https://github.com/Nikita-Filonov/capacity-planner-panel#home)
for project, sprint, capacity, and team screenshots.
