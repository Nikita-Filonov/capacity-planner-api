import pytest

from tests.fixtures.domain import create

pytestmark = pytest.mark.integration


async def test_sprint_details_membership_and_capacity(api_client, team, task_payload):
    sprint_id = team["sprint"]["id"]
    project_id = team["project"]["id"]
    maya = team["maya"]["id"]
    leo = team["leo"]["id"]
    path = f"sprints/{sprint_id}"
    assert (await api_client.get(path)).json() == {"sprint": team["sprint"]}
    assert (await api_client.get("sprints", params={"projectId": project_id})).json() == {"sprints": [team["sprint"]]}

    invalid = await api_client.patch(path, json={"startDate": "2027-01-16", "endDate": "2027-01-15"})
    assert invalid.status_code == 422
    assert (await api_client.patch(path, json={"name": "Checkout Sprint 1"})).json()["sprint"]["name"] == "Checkout Sprint 1"
    await create(api_client, "sprint-tasks", "task", **task_payload)
    await create(
        api_client, "user-vacations", "vacation", userId=maya, reason="DAY_OFF",
        startDate="2027-01-09", endDate="2027-01-12",
    )
    await create(
        api_client, "user-vacations", "vacation", userId=leo, reason="VACATION",
        startDate="2027-01-01", endDate="2027-01-31",
    )
    capacity = (await api_client.get(f"{path}/capacity")).json()
    assert capacity["sprintCapacityByUser"] == {
        str(maya): {"plan": 20.0, "fact": 8.0, "units": "hours", "delta": -12.0, "utilization": 0.4},
        str(leo): {"plan": 2.0, "fact": 0.0, "units": "hours", "delta": -2.0, "utilization": 0.0},
    }
    assert capacity["totalSprintCapacity"]["plan"] == 22
    assert capacity["totalSprintCapacity"]["fact"] == 8

    updated = await api_client.put(f"{path}/users", json={"users": [maya]})
    assert [user["id"] for user in updated.json()["sprint"]["users"]] == [maya]
    assert (await api_client.delete(path)).status_code == 200
    assert (await api_client.get("sprints", params={"projectId": project_id})).json() == {"sprints": []}


async def test_tasks_can_be_moved_cloned_and_deleted(api_client, team, task_payload):
    task = await create(api_client, "sprint-tasks", "task", **task_payload)
    task_path = f"sprint-tasks/{task['id']}"
    assert task["url"] == "https://jira.example.com/browse/ATL-12"
    duplicate = await api_client.post("sprint-tasks", json=task_payload)
    assert duplicate.status_code == 409

    assert (await api_client.patch("sprint-tasks/1000", json={"name": "Missing"})).status_code == 404
    assert (await api_client.patch(task_path, json={"userId": 1000})).status_code == 404
    other_role = await create(api_client, "roles", "role", name="Tester", hoursPerDay=5, adjustmentHoursPerSprint=0)
    tester = await create(
        api_client, "users", "user", roleId=other_role["id"],
        username="Nora", slackId="U003", jiraAccountId="nora",
    )
    assert (await api_client.patch(task_path, json={"userId": tester["id"]})).status_code == 422
    leo = team["leo"]["id"]
    moved = await api_client.patch(task_path, json={"userId": leo, "name": "Verify payment flow", "estimate": 10})
    assert moved.json()["task"] == {**task, "userId": leo, "name": "Verify payment flow", "estimate": 10.0}

    sprint_id = team["sprint"]["id"]
    destination = await create(
        api_client, "sprints", "sprint", name="Next Sprint", projectId=team["project"]["id"],
        startDate="2027-01-18", endDate="2027-01-22", users=[leo],
    )
    cloned = await api_client.post("sprint-tasks/clone", json={
        "sourceUserId": leo, "sourceSprintId": sprint_id,
        "destinationUserId": leo, "destinationSprintId": destination["id"],
    })
    copies = cloned.json()["tasks"]
    assert len(copies) == 1
    assert copies[0] == {**moved.json()["task"], "id": copies[0]["id"], "sprintId": destination["id"]}
    assert copies[0]["id"] != task["id"]
    params = {"userId": leo, "sprintId": sprint_id}
    assert (await api_client.get("sprint-tasks", params=params)).json()["tasks"] == [moved.json()["task"]]
    assert (await api_client.delete(task_path)).status_code == 200
    assert (await api_client.get("sprint-tasks", params=params)).json() == {"tasks": []}


async def test_replacing_members_deduplicates_and_can_clear_the_entire_sprint(api_client, team, task_payload):
    sprint_id = team["sprint"]["id"]
    maya = team["maya"]["id"]
    await create(api_client, "sprint-tasks", "task", **task_payload)

    members_path = f"sprints/{sprint_id}/users"
    updated = await api_client.put(members_path, json={"users": [maya, maya]})
    assert updated.status_code == 200, updated.text
    assert [user["id"] for user in updated.json()["sprint"]["users"]] == [maya]
    cleared = await api_client.put(members_path, json={"users": []})
    assert cleared.status_code == 200, cleared.text
    assert (await api_client.get(f"sprints/{sprint_id}")).json()["sprint"]["users"] == []

    capacity = await api_client.get(f"sprints/{sprint_id}/capacity")
    assert capacity.status_code == 200, capacity.text
    assert capacity.json() == {
        "totalSprintCapacity": {"plan": 0.0, "fact": 0.0, "units": "hours", "delta": 0.0, "utilization": None},
        "sprintCapacityByUser": {},
    }


async def test_zero_planned_hours_preserves_workload_and_returns_null_utilization(api_client, team, task_payload):
    sprint_id = team["sprint"]["id"]
    maya = team["maya"]["id"]
    updated = await api_client.patch(f"roles/{team['role']['id']}", json={"adjustmentHoursPerSprint": 0})
    assert updated.status_code == 200, updated.text
    await create(
        api_client, "user-vacations", "vacation", userId=maya, reason="VACATION",
        startDate=team["sprint"]["startDate"], endDate=team["sprint"]["endDate"],
    )
    await create(api_client, "sprint-tasks", "task", **task_payload)

    capacity = await api_client.get(f"sprints/{sprint_id}/capacity")
    assert capacity.status_code == 200, capacity.text
    assert capacity.json()["sprintCapacityByUser"][str(maya)] == {
        "plan": 0.0, "fact": 8.0, "units": "hours", "delta": 8.0, "utilization": None,
    }
