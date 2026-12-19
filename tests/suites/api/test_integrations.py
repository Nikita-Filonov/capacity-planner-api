import json

import pytest
from httpx import AsyncClient, MockTransport, Response

from main import app
from services.slack.client.base import SlackHTTPClient, get_slack_http_client
from services.trackers.jira.client import JiraHTTPClient, get_jira_http_client
from tests.fixtures.domain import create, create_rule

pytestmark = pytest.mark.integration


def jira_issue(key="ATL-12", assignee="maya", estimate=8, summary="Verify payments"):
    return {
        "id": key,
        "key": key,
        "fields": {
            "summary": summary,
            "project": {"id": "ATL", "key": "ATL"},
            "issuetype": {"id": "10001", "name": "Story"},
            "assignee": {
                "self": f"https://jira.example.com/user/{assignee}",
                "accountId": assignee,
                "displayName": assignee,
            } if assignee else None,
            "customfield_10101": estimate,
        },
    }


@pytest.fixture
async def jira_transport(monkeypatch):
    issues = {"ATL-12": jira_issue()}
    calls = []

    def respond(request):
        data = json.loads(request.content) if request.content else None
        method, path = request.method, request.url.path
        calls.append((method, path, data))
        if method == "POST" and path == "/rest/api/3/search/jql":
            return Response(200, json={"issues": list(issues.values()), "isLast": True})
        if method == "GET" and path.startswith("/rest/api/3/issue/"):
            issue = issues.get(path.rsplit("/", 1)[-1])
            return Response(200, json=issue) if issue else Response(404, json={"errorMessages": ["Not found"]})
        if method == "PUT" and path.startswith("/rest/api/3/issue/"):
            return Response(204)
        raise AssertionError(f"Unexpected Jira request: {method} {path}")

    async with AsyncClient(base_url="https://jira.example.com", transport=MockTransport(respond)) as transport:
        jira_client = JiraHTTPClient(transport)
        monkeypatch.setitem(app.dependency_overrides, get_jira_http_client, lambda: jira_client)
        yield issues, calls


@pytest.fixture
async def jira(api_client, team, jira_transport):
    role = team["role"]["id"]
    await create_rule(api_client, role, "assignee", "assignee")
    await create_rule(api_client, role, "estimate", "customfield_10101")
    return jira_transport


async def test_jira_imports_one_issue_and_updates_the_existing_task(api_client, team, jira):
    issues, calls = jira
    request = {
        "projectId": team["project"]["id"], "sprintId": team["sprint"]["id"],
        "userId": team["maya"]["id"], "taskRef": "https://jira.example.com/browse/ATL-12",
    }
    first = await api_client.post("sprint-tasks/import-from-tracker-for-user", json=request)
    assert first.status_code == 200, first.text
    task = first.json()["task"]
    assert task["name"] == "Verify payments"
    issues["ATL-12"] = jira_issue(estimate=12, summary="Verify wallet payments")
    second = await api_client.post("sprint-tasks/import-from-tracker-for-user", json=request)
    assert second.json()["task"] == {**task, "estimate": 12.0, "name": "Verify wallet payments"}
    assert calls == [("GET", "/rest/api/3/issue/ATL-12", None)] * 2


async def test_jira_imports_users_and_searches_sprints(api_client, team, jira):
    issues, calls = jira
    params = {"projectId": team["project"]["id"], "sprintId": team["sprint"]["id"]}
    imported = await api_client.post(
        "sprint-tasks/import-from-tracker-for-users", json={**params, "taskRef": "ATL-12"},
    )
    assert [(task["key"], task["userId"]) for task in imported.json()["tasks"]] == [
        ("ATL-12", team["maya"]["id"]),
    ]
    issues["ATL-13"] = jira_issue("ATL-13", "leo", 3)
    issues["ATL-14"] = jira_issue("ATL-14", assignee=None)
    issues["ATL-15"] = jira_issue("ATL-15", estimate=None)
    searched = await api_client.post("sprint-tasks/import-from-tracker-for-sprint", json=params)
    assert {(task["key"], task["userId"]) for task in searched.json()["tasks"]} == {
        ("ATL-12", team["maya"]["id"]),
        ("ATL-13", team["leo"]["id"]),
    }
    method, path, body = calls[-1]
    assert (method, path) == ("POST", "/rest/api/3/search/jql")
    assert body["jql"] == 'sprint = "Checkout Sprint" AND project = "ATL" AND issuetype in (10001)'
    assert set(body["fields"]) == {"summary", "project", "issuetype", "assignee", "customfield_10101"}


async def test_jira_pull_and_push_preserve_assignment_and_estimate(api_client, team, task_payload, jira):
    issues, calls = jira
    task = await create(api_client, "sprint-tasks", "task", **task_payload)
    params = {"projectId": team["project"]["id"], "sprintId": team["sprint"]["id"]}
    issues["ATL-12"] = jira_issue(assignee="leo", estimate=11, summary="Review checkout")
    pulled = await api_client.post("sprint-tasks/pull-from-tracker", json=params)
    assert pulled.json()["tasks"] == [
        {**task, "userId": team["leo"]["id"], "estimate": 11.0, "name": "Review checkout"},
    ]
    pushed = await api_client.post(
        "sprint-tasks/push-to-tracker", json={**params, "userId": team["leo"]["id"]},
    )
    assert pushed.json() == pulled.json()
    assert calls[-1] == (
        "PUT", "/rest/api/3/issue/ATL-12",
        {"fields": {"assignee": {"accountId": "leo"}, "customfield_10101": 11.0}},
    )


@pytest.mark.parametrize("operation", ["import-from-tracker-for-user", "import-from-tracker-for-users", "pull-from-tracker", "push-to-tracker"])
async def test_inaccessible_jira_issue_returns_404(api_client, team, task_payload, jira, operation):
    issues, _ = jira
    issues.clear()
    if operation in {"pull-from-tracker", "push-to-tracker"}:
        await create(api_client, "sprint-tasks", "task", **task_payload)
    result = await api_client.post(
        "sprint-tasks/" + operation,
        json={
            "projectId": team["project"]["id"], "sprintId": team["sprint"]["id"],
            "userId": team["maya"]["id"], "taskRef": "ATL-12",
        },
    )
    assert result.status_code == 404
    assert result.json() == {"detail": 'Jira issue "ATL-12" not found or not accessible'}


@pytest.mark.parametrize("operation", [
    "import-from-tracker-for-user", "import-from-tracker-for-users",
    "import-from-tracker-for-sprint", "pull-from-tracker", "push-to-tracker",
])
async def test_tracker_sync_rejects_youtrack_without_calling_jira(api_client, team, jira_transport, operation):
    _, calls = jira_transport
    project_id = team["project"]["id"]
    updated = await api_client.patch(f"projects/{project_id}", json={"tracker": "YOUTRACK"})
    assert updated.status_code == 200, updated.text

    response = await api_client.post(
        f"sprint-tasks/{operation}",
        json={
            "projectId": project_id, "sprintId": team["sprint"]["id"],
            "userId": team["maya"]["id"], "taskRef": "ATL-12",
        },
    )
    assert response.status_code == 400, response.text
    assert response.json() == {"detail": 'Unsupported project tracker "YOUTRACK"'}
    assert calls == []


@pytest.mark.parametrize(("assignee", "estimate"), [
    ("leo", 8),
    (None, 8),
    ("maya", "TBD"),
    ("maya", {"value": 8}),
])
async def test_jira_import_rejects_incompatible_issue_without_creating_a_task(api_client, team, jira, assignee, estimate):
    issues, _ = jira
    issues["ATL-12"] = jira_issue(assignee=assignee, estimate=estimate)
    sprint_id = team["sprint"]["id"]

    response = await api_client.post("sprint-tasks/import-from-tracker-for-user", json={
        "projectId": team["project"]["id"], "sprintId": sprint_id,
        "userId": team["maya"]["id"], "taskRef": "ATL-12",
    })
    assert response.status_code == 404, response.text
    assert response.json() == {"detail": "Task not found or not accessible for the user"}
    assert (await api_client.get("sprint-tasks", params={"sprintId": sprint_id})).json() == {"tasks": []}


@pytest.mark.parametrize("has_estimate_rule", [False, True])
async def test_jira_pull_keeps_task_when_mapping_or_estimate_is_missing(
        api_client, team, task_payload, jira_transport, has_estimate_rule,
):
    issues, calls = jira_transport
    role_id = team["role"]["id"]
    await create_rule(api_client, role_id, "assignee", "assignee")
    if has_estimate_rule:
        await create_rule(api_client, role_id, "estimate", "customfield_10101")
    issues["ATL-12"] = jira_issue(assignee="leo", estimate=None, summary="Updated on Jira")
    task = await create(api_client, "sprint-tasks", "task", **task_payload)

    response = await api_client.post("sprint-tasks/pull-from-tracker", json={
        "projectId": team["project"]["id"], "sprintId": team["sprint"]["id"],
    })
    assert response.status_code == 200, response.text
    assert response.json() == {"tasks": [task]}
    assert calls == [("GET", "/rest/api/3/issue/ATL-12", None)]


@pytest.fixture
async def slack_requests(monkeypatch):
    requests = []

    def respond(request):
        requests.append(request)
        return Response(200, text="ok")

    async with AsyncClient(transport=MockTransport(respond)) as transport:
        slack = SlackHTTPClient(transport)
        monkeypatch.setitem(app.dependency_overrides, get_slack_http_client, lambda: slack)
        yield requests


async def test_slack_report_contains_capacity_tasks_and_overlapping_vacations(api_client, team, task_payload, slack_requests):
    await create(api_client, "sprint-tasks", "task", **task_payload)
    await create(
        api_client, "user-vacations", "vacation", userId=team["maya"]["id"], reason="VACATION",
        startDate="2027-01-12", endDate="2027-01-13",
    )
    await create(
        api_client, "user-vacations", "vacation", userId=team["maya"]["id"], reason="SICK_LEAVE",
        startDate="2027-02-15", endDate="2027-02-16",
    )
    webhook = "https://slack.example.com/hook"
    await api_client.patch(
        f"project-settings/{team['project']['id']}",
        json={"slackMentions": ["U042"], "slackChannelWebhook": webhook},
    )
    path = f"sprints/{team['sprint']['id']}/publish-capacity-report"
    response = await api_client.post(path, json={"channel": "SLACK"})
    assert response.status_code == 200, response.text
    unsupported = await api_client.post(path, json={"channel": "EMAIL"})
    assert unsupported.status_code == 400

    assert len(slack_requests) == 1
    request = slack_requests[0]
    assert request.method == "POST" and str(request.url) == webhook
    assert json.loads(request.content)["blocks"]
    payload = request.content.decode()
    assert all(value in payload for value in ("Atlas Checkout", "Verify payments", "ATL-12", "U042", "U001", "Vacations"))
    assert "Sick leave" not in payload


async def test_slack_report_limits_visible_tasks_but_counts_all_estimates(api_client, team, task_payload, slack_requests):
    for number in reversed(range(10, 30)):
        await create(api_client, "sprint-tasks", "task", **{
            **task_payload, "key": f"ATL-{number}", "name": None, "estimate": 2, "important": False,
        })
    settings = await api_client.patch(f"project-settings/{team['project']['id']}", json={
        "slackChannelWebhook": "https://slack.example.com/hook",
    })
    assert settings.status_code == 200, settings.text

    response = await api_client.post(f"sprints/{team['sprint']['id']}/publish-capacity-report", json={"channel": "SLACK"})
    assert response.status_code == 200, response.text
    assert len(slack_requests) == 1
    blocks = json.loads(slack_requests[0].content)["blocks"]
    sections = [block["text"]["text"] for block in blocks if block.get("text")]
    tasks = next(section for section in sections if "ATL-10" in section)
    assert tasks.count("• ") == 19
    assert tasks.index("ATL-10") < tasks.index("ATL-28")
    assert "ATL-29" not in tasks
    assert tasks.endswith("_… and 1 more tasks hidden_")
    assert any("_No tasks assigned_" in section for section in sections)
    assert not any("Vacations & Time off" in section for section in sections)
    fields = [field["text"] for block in blocks for field in block.get("fields") or []]
    assert fields.count("*Fact:* 40h") == 2  # Sprint total and the overloaded participant.
    assert "*Overload:* 8h 🔴" in fields
