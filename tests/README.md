# Tests

`tests/suites` mirrors the application domains. Unit tests cover calculations,
the cache and HTTP transport. API tests make requests through FastAPI and use
PostgreSQL for persistence. Jira and Slack requests use in-process HTTP mocks.
The OpenAPI snapshot records routes, methods, query aliases, payload fields and
success status codes. An asterisk marks a required field.

```sh
python -m pip install -r requirements.txt -r requirements-test.txt
python -m pytest -m 'not integration'
```

Use a dedicated PostgreSQL instance with a role that can create databases.
The suite migrates a temporary template and clones it for each integration test.
Both the template and the individual databases are dropped after the run.

```sh
CAPACITY_TEST_POSTGRES_DSN=postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/postgres \
  python -m pytest --cov=apps --cov=services --cov=libs --cov=config --cov=main --cov-report=term-missing
```
