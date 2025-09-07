from fastapi import HTTPException, status

from apps.sprints.schema.sprint_tasks.sync import PushSprintTasksToTrackerRequestSchema
from libs.asynchronous.gather import bounded_gather
from services.postgres.models import SprintTasksModel
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.issues.client import JiraIssuesHTTPClientError
from services.trackers.jira.issues.schema import JiraUpdateIssueRequestSchema
from services.trackers.jira.schema import JiraAccountRefSchema


async def push_sprint_task_to_jira(
        sprint_task: SprintTasksModel,
        jira_http_client: JiraHTTPClient,
        role_tracker_rules_repository: RoleTrackerRulesRepository
):
    try:
        jira_issue = await jira_http_client.issues.get_issue(sprint_task.key)
    except JiraIssuesHTTPClientError:
        raise HTTPException(
            detail=f'Jira issue "{sprint_task.key}" not found or not accessible',
            status_code=status.HTTP_404_NOT_FOUND,
        )

    assignee_rule = await role_tracker_rules_repository.get_jira_assignee(
        role_id=sprint_task.user.role_id,
        tracker_project_id=jira_issue.project_id,
        tracker_issue_type_id=jira_issue.issue_type_id
    )
    estimate_rule = await role_tracker_rules_repository.get_jira_estimate(
        role_id=sprint_task.user.role_id,
        tracker_project_id=jira_issue.project_id,
        tracker_issue_type_id=jira_issue.issue_type_id
    )

    jira_issue_update_request = JiraUpdateIssueRequestSchema()
    if estimate_rule:
        jira_issue_update_request = jira_issue_update_request.set_float_field(
            key=estimate_rule.tracker_field_id,
            value=sprint_task.estimate
        )

    if assignee_rule:
        jira_issue_update_request = jira_issue_update_request.set_account_field(
            key=assignee_rule.tracker_field_id,
            value=JiraAccountRefSchema(account_id=sprint_task.user.jira_account_id)
        )

    await jira_http_client.issues.update_issue_api(sprint_task.key, jira_issue_update_request)


async def push_sprint_tasks_to_jira(
        request: PushSprintTasksToTrackerRequestSchema,
        jira_http_client: JiraHTTPClient,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
):
    tasks = await sprint_tasks_repository.filter_full(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )

    await bounded_gather([
        push_sprint_task_to_jira(
            sprint_task=task,
            jira_http_client=jira_http_client,
            role_tracker_rules_repository=role_tracker_rules_repository
        )
        for task in tasks
    ])

    return await sprint_tasks_repository.filter(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )
