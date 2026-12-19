import pytest

from tests.fixtures.domain import create, create_rule

pytestmark = pytest.mark.integration


async def test_projects_and_default_settings(api_client):
    project = await create(api_client, "projects", "project", name="Atlas", tracker="JIRA", trackerProjectId="ATL")
    project_id = project["id"]
    assert (await api_client.get("projects")).json() == {"projects": [project]}
    assert (await api_client.get(f"projects/{project_id}")).json() == {"project": project}

    settings_path = f"project-settings/{project_id}"
    assert (await api_client.get(settings_path)).json() == {
        "settings": {"projectId": project_id, "slackMentions": [], "slackChannelWebhook": None},
    }
    updated = await api_client.patch(
        settings_path, json={"slackMentions": ["U001"], "slackChannelWebhook": "https://slack.example.com/hook"},
    )
    assert updated.json()["settings"]["slackMentions"] == ["U001"]
    assert (await api_client.get(settings_path)).json() == updated.json()

    renamed = await api_client.patch(f"projects/{project_id}", json={"name": "Atlas Checkout"})
    assert renamed.json()["project"] == {**project, "name": "Atlas Checkout"}
    assert (await api_client.delete(f"projects/{project_id}")).status_code == 200
    assert (await api_client.get("projects")).json() == {"projects": []}


async def test_roles_users_and_tracker_rules(api_client):
    role = await create(api_client, "roles", "role", name="Engineer", hoursPerDay=6, adjustmentHoursPerSprint=2)
    role_id = role["id"]
    assert (await api_client.get("roles")).json() == {"roles": [role]}
    assert (await api_client.get(f"roles/{role_id}")).json() == {"role": role}
    edited_role = await api_client.patch(f"roles/{role_id}", json={"hoursPerDay": 5, "adjustmentHoursPerSprint": 3})
    assert edited_role.json()["role"]["hoursPerDay"] == 5

    user = await create(
        api_client, "users", "user", roleId=role_id,
        username="Maya", slackId="U001", jiraAccountId="maya",
    )
    user_path = f"users/{user['id']}"
    assert (await api_client.get("users")).json() == {"users": [user]}
    assert (await api_client.get(user_path)).json() == {"user": user}
    assert (await api_client.patch(user_path, json={"username": "Maya Chen"})).json()["user"]["username"] == "Maya Chen"

    rule = await create_rule(api_client, role_id, "assignee", "assignee")
    rule_path = f"role-tracker-rules/{rule['id']}"
    assert (await api_client.get(rule_path)).json() == {"rule": rule}
    assert (await api_client.get("role-tracker-rules", params={"roleId": role_id})).json() == {"rules": [rule]}
    duplicate = await api_client.post("role-tracker-rules", json={key: value for key, value in rule.items() if key != "id"})
    assert duplicate.status_code == 409
    assert "already exists" in duplicate.json()["detail"]
    new_rule = await api_client.patch(rule_path, json={"trackerFieldId": "customfield_10000"})
    assert new_rule.json()["rule"]["trackerFieldId"] == "customfield_10000"
    assert (await api_client.delete(rule_path)).status_code == 200
    assert (await api_client.get("role-tracker-rules", params={"roleId": role_id})).json() == {"rules": []}

    vacation = await create(
        api_client, "user-vacations", "vacation", userId=user["id"], reason="DAY_OFF",
        startDate="2027-01-12", endDate="2027-01-12",
    )
    vacation_path = f"user-vacations/{vacation['id']}"
    assert (await api_client.get(vacation_path)).json() == {"vacation": vacation}
    assert (await api_client.get("user-vacations", params={"userId": user["id"]})).json() == {"vacations": [vacation]}
    edited = await api_client.patch(
        vacation_path, json={"reason": "VACATION", "startDate": "2027-01-12", "endDate": "2027-01-13"},
    )
    assert edited.json()["vacation"]["reason"] == "VACATION"
    assert (await api_client.delete(vacation_path)).status_code == 200
    assert (await api_client.get("user-vacations", params={"userId": user["id"]})).json() == {"vacations": []}
    assert (await api_client.delete(user_path)).status_code == 200
    assert (await api_client.delete(f"roles/{role_id}")).status_code == 200


@pytest.mark.parametrize(
    ("path", "payload", "field"),
    [
        ("projects", {"name": "", "tracker": "JIRA", "trackerProjectId": "ATL"}, "name"),
        ("roles", {"name": "Engineer", "hoursPerDay": 25, "adjustmentHoursPerSprint": 2}, "hoursPerDay"),
        ("users", {"roleId": 1, "username": ""}, "username"),
        ("sprints", {"name": "Sprint", "startDate": "2027-01-15", "endDate": "2027-01-11", "projectId": 1, "users": []}, None),
        ("sprint-tasks", {"key": "ATL-12", "estimate": 0, "userId": 1, "sprintId": 1, "important": False}, "estimate"),
    ],
)
async def test_validation_rejects_invalid_values(api_client, path, payload, field):
    response = await api_client.post(path, json=payload)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == (["body", field] if field else ["body"])
