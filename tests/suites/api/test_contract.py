from pathlib import Path

from fastapi.testclient import TestClient

from main import app

CONTRACT_FILE = Path(__file__).resolve().parents[2] / "contracts" / "public-api-v1.txt"


def payload_fields(specification, message):
    schema = message.get("content", {}).get("application/json", {}).get("schema", {})
    if "$ref" in schema:
        schema = specification["components"]["schemas"][schema["$ref"].rsplit("/", 1)[-1]]
    required = set(schema.get("required", ()))
    return ", ".join(
        field + ("*" if field in required else "")
        for field in sorted(schema.get("properties", ()))
    ) or "-"


def public_contract():
    specification = app.openapi()
    rows = []
    for path, operations in sorted(specification["paths"].items()):
        if not path.startswith("/api/v1/"):
            continue
        for method, operation in sorted(operations.items()):
            query = ", ".join(sorted(
                parameter["name"] + ("*" if parameter.get("required") else "")
                for parameter in operation.get("parameters", [])
                if parameter["in"] == "query"
            )) or "-"
            body = payload_fields(specification, operation.get("requestBody", {}))
            responses = "; ".join(
                f"{status} ({payload_fields(specification, message)})"
                for status, message in sorted(operation["responses"].items())
                if status.startswith("2")
            )
            rows.append(
                f"{method.upper()} {path} | query: {query} | body: {body} | response: {responses}"
            )
    return "\n".join(rows) + "\n"


def test_public_openapi_preserves_routes_query_aliases_and_payloads():
    assert public_contract() == CONTRACT_FILE.read_text(encoding="utf-8")


def test_health_and_documentation():
    with TestClient(app) as client:
        for path in ("/alive", "/ready"):
            response = client.get(path)
            assert response.status_code == 200
            assert response.json() == {"status": "ok"}
        for path in ("/docs", "/redoc"):
            response = client.get(path)
            assert response.status_code == 200
            assert "/openapi.json" in response.text
        assert "/ready" not in client.get("/openapi.json").json()["paths"]
