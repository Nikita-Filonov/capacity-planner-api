from typing import Sequence

from apps.sprints.schema.sprint_tasks.sync import (
    ImportSprintTaskFromTrackerForUserRequestSchema,
    ImportSprintTasksFromTrackerForUsersRequestSchema,
    ImportSprintTasksFromTrackerForSprintRequestSchema,
)
from libs.asynchronous.gather import bounded_gather
from libs.constants.time_unit import TimeUnit
from libs.constants.tracker import Tracker
from services.postgres.models import SprintTasksModel, ProjectsModel, UsersModel, SprintsModel
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, CreateSprintTaskDict
from services.postgres.repositories.sprints import SprintsRepository
from services.postgres.repositories.users import UsersRepository
from services.trackers.jira.client import JiraHTTPClient
from services.trackers.jira.schema import JiraIssueSchema
from services.trackers.jira.tools import get_jira_key


async def create_sprint_task_from_jira_core(
        user: UsersModel,
        sprint: SprintsModel,
        jira_issue: JiraIssueSchema,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> SprintTasksModel | None:
    assignee_rule = await role_tracker_rules_repository.get_jira_assignee(
        role_id=user.role_id,
        tracker_project_id=jira_issue.project_id,
        tracker_issue_type_id=jira_issue.issue_type_id
    )
    if assignee_rule is None:
        return

    issue_assignee = jira_issue.get_user_field_or_none(assignee_rule.tracker_field_id)
    if issue_assignee and (issue_assignee.account_id == user.jira_account_id):
        estimate_rule = await role_tracker_rules_repository.get_jira_estimate(
            role_id=user.role_id,
            tracker_project_id=jira_issue.project_id,
            tracker_issue_type_id=jira_issue.issue_type_id
        )

        return await sprint_tasks_repository.create(
            CreateSprintTaskDict(
                key=jira_issue.key,
                units=TimeUnit.HOURS,
                tracker=Tracker.JIRA,
                user_id=user.id,
                estimate=jira_issue.get_float_field(estimate_rule.tracker_field_id),
                sprint_id=sprint.id
            )
        )


async def import_sprint_tasks_from_jira_for_sprint(
        request: ImportSprintTasksFromTrackerForSprintRequestSchema,
        project: ProjectsModel,
        jira_http_client: JiraHTTPClient,
        sprints_repository: SprintsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
):
    sprint = await sprints_repository.get_by_id_with_users(request.sprint_id)
    tracker_rules = await role_tracker_rules_repository.filter_for_jira(
        role_ids=[user.role_id for user in sprint.users],
        tracker_project_id=project.tracker_project_id
    )

    jira_issues_response = await jira_http_client.search.search_issues(
        fields=list({rule.tracker_field_id for rule in tracker_rules}),
        sprint_id=sprint.name,
        project_id=project.tracker_project_id,
        issue_type_ids=list({rule.tracker_issue_type_id for rule in tracker_rules})
    )

    await bounded_gather([
        create_sprint_task_from_jira_core(
            user=user,
            sprint=sprint,
            jira_issue=jira_issue,
            sprint_tasks_repository=sprint_tasks_repository,
            role_tracker_rules_repository=role_tracker_rules_repository
        )
        for user in sprint.users
        for jira_issue in jira_issues_response.issues
    ])

    return await sprint_tasks_repository.filter(sprint_id=sprint.id)


async def import_sprint_tasks_from_jira_for_users(
        request: ImportSprintTasksFromTrackerForUsersRequestSchema,
        jira_http_client: JiraHTTPClient,
        sprints_repository: SprintsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> Sequence[SprintTasksModel]:
    sprint = await sprints_repository.get_by_id_with_users(request.sprint_id)
    jira_issue = await jira_http_client.issues.get_issue(get_jira_key(request.task_ref))

    await bounded_gather([
        create_sprint_task_from_jira_core(
            user=user,
            sprint=sprint,
            jira_issue=jira_issue,
            sprint_tasks_repository=sprint_tasks_repository,
            role_tracker_rules_repository=role_tracker_rules_repository
        )
        for user in sprint.users
    ])

    return await sprint_tasks_repository.filter(sprint_id=sprint.id)


async def import_sprint_task_from_jira_for_user(
        request: ImportSprintTaskFromTrackerForUserRequestSchema,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        sprints_repository: SprintsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> SprintTasksModel:
    user = await users_repository.get_by_id(request.user_id)
    sprint = await sprints_repository.get_by_id_with_users(request.sprint_id)
    jira_issue = await jira_http_client.issues.get_issue(get_jira_key(request.task_ref))

    return await create_sprint_task_from_jira_core(
        user=user,
        sprint=sprint,
        jira_issue=jira_issue,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )
