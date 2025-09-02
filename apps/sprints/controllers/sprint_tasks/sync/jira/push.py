from apps.roles.constants.tracker_field_type import TrackerFieldType
from apps.sprints.schema.sprint_tasks.sync import PushSprintTasksToTrackerRequestSchema
from libs.constants.tracker import Tracker
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.issues.schema import JiraUpdateIssueRequestSchema
from services.trackers.jira.schema import JiraAccountRefSchema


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

        jira_issue_update_request = JiraUpdateIssueRequestSchema()
        if estimate_rule:
            jira_issue_update_request = jira_issue_update_request.set_float_field(
                key=estimate_rule.tracker_field_id,
                value=task.estimate
            )

        if assignee_rule:
            jira_issue_update_request = jira_issue_update_request.set_account_field(
                key=assignee_rule.tracker_field_id,
                value=JiraAccountRefSchema(account_id=task.user.jira_account_id)
            )

        await jira_http_client.issues.update_issue_api(task.key, jira_issue_update_request)

    return await sprint_tasks_repository.filter(
        user_id=request.user_id,
        sprint_id=request.sprint_id,
    )
