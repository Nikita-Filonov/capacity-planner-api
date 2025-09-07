from fastapi import HTTPException, status

from apps.sprints.controllers.sprint_tasks.sync.jira.importer import (
    import_sprint_task_from_jira_for_user,
    import_sprint_tasks_from_jira_for_users,
    import_sprint_tasks_from_jira_for_sprint
)
from apps.sprints.controllers.sprint_tasks.sync.jira.pull import pull_sprint_tasks_from_jira
from apps.sprints.controllers.sprint_tasks.sync.jira.push import push_sprint_tasks_to_jira
from apps.sprints.schema.sprint_tasks.base import (
    SprintTaskSchema,
    GetSprintTaskResponseSchema,
    GetSprintTasksResponseSchema,
)
from apps.sprints.schema.sprint_tasks.sync import (
    PushSprintTasksToTrackerRequestSchema,
    PullSprintTasksFromTrackerRequestSchema,
    ImportSprintTaskFromTrackerForUserRequestSchema,
    ImportSprintTasksFromTrackerForUsersRequestSchema,
    ImportSprintTasksFromTrackerForSprintRequestSchema
)
from libs.constants.tracker import Tracker
from services.postgres.repositories.projects import ProjectsRepository
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.postgres.repositories.sprints import SprintsRepository
from services.postgres.repositories.users import UsersRepository
from services.trackers.jira.client import JiraHTTPClient


async def import_sprint_task_from_tracker_for_user(
        request: ImportSprintTaskFromTrackerForUserRequestSchema,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        sprints_repository: SprintsRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetSprintTaskResponseSchema:
    project = await projects_repository.get_by_id(request.project_id)

    match project.tracker:
        case Tracker.JIRA:
            task = await import_sprint_task_from_jira_for_user(
                request=request,
                jira_http_client=jira_http_client,
                users_repository=users_repository,
                sprints_repository=sprints_repository,
                sprint_tasks_repository=sprint_tasks_repository,
                role_tracker_rules_repository=role_tracker_rules_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported project tracker "{project.tracker}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    if not task:
        raise HTTPException(
            detail="Task not found or not accessible for the user",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return GetSprintTaskResponseSchema(task=SprintTaskSchema.model_validate(task))


async def import_sprint_tasks_from_tracker_for_users(
        request: ImportSprintTasksFromTrackerForUsersRequestSchema,
        jira_http_client: JiraHTTPClient,
        sprints_repository: SprintsRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetSprintTasksResponseSchema:
    project = await projects_repository.get_by_id(request.project_id)

    match project.tracker:
        case Tracker.JIRA:
            tasks = await import_sprint_tasks_from_jira_for_users(
                request=request,
                jira_http_client=jira_http_client,
                sprints_repository=sprints_repository,
                sprint_tasks_repository=sprint_tasks_repository,
                role_tracker_rules_repository=role_tracker_rules_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported project tracker "{project.tracker}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    return GetSprintTasksResponseSchema(tasks=[SprintTaskSchema.model_validate(task) for task in tasks])


async def import_sprint_tasks_from_tracker_for_sprint(
        request: ImportSprintTasksFromTrackerForSprintRequestSchema,
        jira_http_client: JiraHTTPClient,
        sprints_repository: SprintsRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetSprintTasksResponseSchema:
    project = await projects_repository.get_by_id(request.project_id)

    match project.tracker:
        case Tracker.JIRA:
            tasks = await import_sprint_tasks_from_jira_for_sprint(
                request=request,
                project=project,
                jira_http_client=jira_http_client,
                sprints_repository=sprints_repository,
                sprint_tasks_repository=sprint_tasks_repository,
                role_tracker_rules_repository=role_tracker_rules_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported project tracker "{project.tracker}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    return GetSprintTasksResponseSchema(tasks=[SprintTaskSchema.model_validate(task) for task in tasks])


async def pull_sprint_tasks_from_tracker(
        request: PullSprintTasksFromTrackerRequestSchema,
        jira_http_client: JiraHTTPClient,
        users_repository: UsersRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetSprintTasksResponseSchema:
    project = await projects_repository.get_by_id(request.project_id)

    match project.tracker:
        case Tracker.JIRA:
            tasks = await pull_sprint_tasks_from_jira(
                request=request,
                jira_http_client=jira_http_client,
                users_repository=users_repository,
                sprint_tasks_repository=sprint_tasks_repository,
                role_tracker_rules_repository=role_tracker_rules_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported project tracker "{project.tracker}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    return GetSprintTasksResponseSchema(tasks=[SprintTaskSchema.model_validate(task) for task in tasks])


async def push_sprint_tasks_to_tracker(
        request: PushSprintTasksToTrackerRequestSchema,
        jira_http_client: JiraHTTPClient,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetSprintTasksResponseSchema:
    project = await projects_repository.get_by_id(request.project_id)

    match project.tracker:
        case Tracker.JIRA:
            tasks = await push_sprint_tasks_to_jira(
                request=request,
                jira_http_client=jira_http_client,
                sprint_tasks_repository=sprint_tasks_repository,
                role_tracker_rules_repository=role_tracker_rules_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported project tracker "{project.tracker}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )

    return GetSprintTasksResponseSchema(tasks=[SprintTaskSchema.model_validate(task) for task in tasks])
