from typing import Sequence

from fastapi import HTTPException, status

from apps.sprints.schema.sprint_tasks.sync import PullSprintTasksFromTrackerRequestSchema
from libs.asynchronous.gather import bounded_gather
from services.postgres.models import SprintTasksModel
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, UpdateSprintTaskDict
from services.postgres.repositories.users import UsersRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.issues.client import JiraIssuesHTTPClientError


async def pull_sprint_task_from_jira(
        sprint_task: SprintTasksModel,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        sprint_tasks_repository: SprintTasksRepository,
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

    if (not assignee_rule) or (not estimate_rule):
        return

    jira_issue_user = jira_issue.get_user_field_or_none(assignee_rule.tracker_field_id)
    jira_issue_estimate = jira_issue.get_float_field_or_none(estimate_rule.tracker_field_id)
    new_user = await users_repository.get_by_jira_account_id(jira_issue_user.account_id)

    await sprint_tasks_repository.update(
        data=UpdateSprintTaskDict(user_id=new_user.id, estimate=jira_issue_estimate),
        sprint_task_id=sprint_task.id
    )


async def pull_sprint_tasks_from_jira(
        request: PullSprintTasksFromTrackerRequestSchema,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> Sequence[SprintTasksModel]:
    tasks = await sprint_tasks_repository.filter_full(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )

    await bounded_gather([
        pull_sprint_task_from_jira(
            sprint_task=task,
            jira_http_client=jira_http_client,
            users_repository=users_repository,
            sprint_tasks_repository=sprint_tasks_repository,
            role_tracker_rules_repository=role_tracker_rules_repository
        )
        for task in tasks
    ])

    return await sprint_tasks_repository.filter(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )
