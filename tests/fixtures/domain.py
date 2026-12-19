import pytest


async def create(client, path, envelope, **data):
    response = await client.post(path, json=data)
    assert response.status_code == 200, response.text
    return response.json()[envelope]


async def create_rule(client, role_id, field_type, field_id):
    return await create(
        client, "role-tracker-rules", "rule",
        roleId=role_id, tracker="JIRA", trackerFieldId=field_id,
        trackerFieldType=field_type, trackerProjectId="ATL", trackerProjectKey="ATL",
        trackerIssueTypeId="10001", trackerIssueTypeKey="Story",
    )


@pytest.fixture
async def team(api_client):
    project = await create(api_client, "projects", "project", name="Atlas Checkout", tracker="JIRA", trackerProjectId="ATL")
    role = await create(api_client, "roles", "role", name="Engineer", hoursPerDay=6, adjustmentHoursPerSprint=2)
    maya = await create(api_client, "users", "user", roleId=role["id"], username="Maya Chen", slackId="U001", jiraAccountId="maya")
    leo = await create(api_client, "users", "user", roleId=role["id"], username="Leo Rivera", slackId="U002", jiraAccountId="leo")
    sprint = await create(
        api_client, "sprints", "sprint", name="Checkout Sprint",
        startDate="2027-01-11", endDate="2027-01-15",
        projectId=project["id"], users=[maya["id"], leo["id"]],
    )
    return {"project": project, "role": role, "maya": maya, "leo": leo, "sprint": sprint}


@pytest.fixture
def task_payload(team):
    return {
        "key": "ATL-12",
        "name": "Verify payments",
        "estimate": 8,
        "userId": team["maya"]["id"],
        "sprintId": team["sprint"]["id"],
        "important": True,
    }
