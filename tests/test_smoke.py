from uuid import uuid4

from fastapi.testclient import TestClient

from main import app


def test_health_routes_and_openapi():
    with TestClient(app) as client:
        for route in ("/alive", "/ready"):
            response = client.get(route)
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}

        schema = client.get("/openapi.json").json()
        assert "/api/v1/sprints/{sprint_id}/capacity" in schema["paths"]


def test_projects_round_trip():
    data = {
        "name": "Demo checkout",
        "tracker": "JIRA",
        "trackerProjectId": uuid4().hex[:12],
    }
    with TestClient(app) as client:
        created = client.post("/api/v1/projects", json=data)
        assert created.status_code == 200, created.text
        project = created.json()["project"]
        project_url = f"/api/v1/projects/{project['id']}"

        try:
            assert client.get(project_url).json() == {"project": project}
            listing = client.get("/api/v1/projects").json()
            assert project in listing["projects"]
        finally:
            assert client.delete(project_url).status_code == 200
