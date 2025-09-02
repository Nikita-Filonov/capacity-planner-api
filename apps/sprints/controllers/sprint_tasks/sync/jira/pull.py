from typing import Sequence

from apps.roles.constants.tracker_field_type import TrackerFieldType
from apps.sprints.schema.sprint_tasks.sync import PullSprintTasksFromTrackerRequestSchema
from libs.constants.tracker import Tracker
from services.postgres.models import SprintTasksModel, RoleTrackerRulesModel
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, UpdateSprintTaskDict
from services.postgres.repositories.users import UsersRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.schema import JiraIssueSchema


# TODO поработать с ошибками

async def build_update_sprint_task_dict(
        jira_issue: JiraIssueSchema,
        assignee_rule: RoleTrackerRulesModel | None,
        estimate_rule: RoleTrackerRulesModel | None,
        users_repository: UsersRepository
) -> UpdateSprintTaskDict:
    result = UpdateSprintTaskDict()

    jira_issue_user = (
        jira_issue.get_user_field_or_none(assignee_rule.tracker_field_id)
        if assignee_rule else None
    )
    if jira_issue_user is not None:
        new_user = await users_repository.get_by_jira_account_id(jira_issue_user.account_id)
        if new_user:
            result['user_id'] = new_user.id

    jira_issue_estimate = (
        jira_issue.get_float_field_or_none(estimate_rule.tracker_field_id)
        if estimate_rule else None
    )
    if jira_issue_estimate is not None:
        result['estimate'] = jira_issue_estimate

    return result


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

    for task in tasks:
        jira_issue = await jira_http_client.issues.get_issue(task.key)

        assignee_rule = await role_tracker_rules_repository.get(
            role_id=task.user.role_id,
            tracker=Tracker.JIRA,
            tracker_field_type=TrackerFieldType.ASSIGNEE,
            tracker_project_id=jira_issue.project_id,
            tracker_issue_type_id=jira_issue.issue_type_id
        )
        estimate_rule = await role_tracker_rules_repository.get(
            role_id=task.user.role_id,
            tracker=Tracker.JIRA,
            tracker_field_type=TrackerFieldType.ESTIMATE,
            tracker_project_id=jira_issue.project_id,
            tracker_issue_type_id=jira_issue.issue_type_id
        )

        payload = await build_update_sprint_task_dict(
            jira_issue=jira_issue,
            assignee_rule=assignee_rule,
            estimate_rule=estimate_rule,
            users_repository=users_repository
        )
        if not payload:
            continue

        await sprint_tasks_repository.update(data=payload, sprint_task_id=task.id)

    return await sprint_tasks_repository.filter(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )
