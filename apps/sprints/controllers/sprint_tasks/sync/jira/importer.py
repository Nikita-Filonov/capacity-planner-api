from apps.roles.constants.tracker_field_type import TrackerFieldType
from apps.sprints.schema.sprint_tasks.sync import ImportSprintTaskFromTrackerRequestSchema
from libs.constants.time_unit import TimeUnit
from libs.constants.tracker import Tracker
from services.postgres.models import SprintTasksModel
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, CreateSprintTaskDict
from services.postgres.repositories.users import UsersRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.tools import get_jira_key


async def import_sprint_task_from_jira(
        request: ImportSprintTaskFromTrackerRequestSchema,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> SprintTasksModel:
    user = await users_repository.get_by_id(request.user_id)
    issue = await jira_http_client.issues.get_issue(get_jira_key(request.task_ref))

    estimate_rule = await role_tracker_rules_repository.get(
        role_id=user.role_id,
        tracker=Tracker.JIRA,
        tracker_field_type=TrackerFieldType.ESTIMATE,
        tracker_project_id=issue.project_id,
        tracker_issue_type_id=issue.issue_type_id
    )

    return await sprint_tasks_repository.create(
        CreateSprintTaskDict(
            key=issue.key,
            units=TimeUnit.HOURS,
            tracker=Tracker.JIRA,
            user_id=request.user_id,
            estimate=issue.get_float_field(estimate_rule.tracker_field_id),
            sprint_id=request.sprint_id
        )
    )
