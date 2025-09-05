from typing import Annotated

from fastapi import APIRouter, Depends

from apps.sprints.controllers.sprint_tasks.base import (
    get_sprint_tasks,
    create_sprint_task,
    update_sprint_task,
    delete_sprint_task
)
from apps.sprints.controllers.sprint_tasks.clone import clone_sprint_tasks
from apps.sprints.controllers.sprint_tasks.sync.base import (
    push_sprint_tasks_to_tracker,
    pull_sprint_tasks_from_tracker,
    import_sprint_task_from_tracker_for_user,
    import_sprint_tasks_from_tracker_for_users,
    import_sprint_tasks_from_tracker_for_sprint
)
from apps.sprints.schema.sprint_tasks.base import (
    GetSprintTasksQuerySchema,
    GetSprintTaskResponseSchema,
    GetSprintTasksResponseSchema,
    CreateSprintTaskRequestSchema,
    UpdateSprintTaskRequestSchema,
)
from apps.sprints.schema.sprint_tasks.clone import CloneSprintTasksRequestSchema
from apps.sprints.schema.sprint_tasks.sync import (
    PushSprintTasksToTrackerRequestSchema,
    PullSprintTasksFromTrackerRequestSchema,
    ImportSprintTaskFromTrackerForUserRequestSchema,
    ImportSprintTasksFromTrackerForUsersRequestSchema,
    ImportSprintTasksFromTrackerForSprintRequestSchema
)
from libs.routes import APIRoutes
from services.postgres.repositories.projects import ProjectsRepository, get_projects_repository
from services.postgres.repositories.role_tracker_rules import (
    RoleTrackerRulesRepository,
    get_role_tracker_rules_repository
)
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, get_sprint_tasks_repository
from services.postgres.repositories.sprints import SprintsRepository, get_sprints_repository
from services.postgres.repositories.users import UsersRepository, get_users_repository
from services.trackers.jira.client import JiraHTTPClient, get_jira_http_client

sprint_tasks_router = APIRouter(
    prefix=APIRoutes.SPRINT_TASKS,
    tags=[APIRoutes.SPRINT_TASKS.as_tag()]
)


@sprint_tasks_router.get('', response_model=GetSprintTasksResponseSchema)
async def get_sprint_tasks_view(
        query: Annotated[GetSprintTasksQuerySchema, Depends(GetSprintTasksQuerySchema.as_query)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)]
):
    return await get_sprint_tasks(query, sprint_tasks_repository)


@sprint_tasks_router.post('', response_model=GetSprintTaskResponseSchema)
async def create_sprint_task_view(
        request: CreateSprintTaskRequestSchema,
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)]
):
    return await create_sprint_task(request, sprint_tasks_repository)


@sprint_tasks_router.post('/clone', response_model=GetSprintTasksResponseSchema)
async def clone_sprint_tasks_view(
        request: CloneSprintTasksRequestSchema,
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)]
):
    return await clone_sprint_tasks(request, sprint_tasks_repository)


@sprint_tasks_router.post('/import-from-tracker-for-user', response_model=GetSprintTaskResponseSchema)
async def import_sprint_task_from_tracker_for_user_view(
        request: ImportSprintTaskFromTrackerForUserRequestSchema,
        jira_http_client: Annotated[JiraHTTPClient, Depends(get_jira_http_client)],
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)],
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await import_sprint_task_from_tracker_for_user(
        request=request,
        jira_http_client=jira_http_client,
        users_repository=users_repository,
        sprints_repository=sprints_repository,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )


@sprint_tasks_router.post('/import-from-tracker-for-users', response_model=GetSprintTasksResponseSchema)
async def import_sprint_tasks_from_tracker_for_users_view(
        request: ImportSprintTasksFromTrackerForUsersRequestSchema,
        jira_http_client: Annotated[JiraHTTPClient, Depends(get_jira_http_client)],
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await import_sprint_tasks_from_tracker_for_users(
        request=request,
        jira_http_client=jira_http_client,
        sprints_repository=sprints_repository,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )


@sprint_tasks_router.post('/import-from-tracker-for-sprint', response_model=GetSprintTasksResponseSchema)
async def import_sprint_tasks_from_tracker_for_sprint_view(
        request: ImportSprintTasksFromTrackerForSprintRequestSchema,
        jira_http_client: Annotated[JiraHTTPClient, Depends(get_jira_http_client)],
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await import_sprint_tasks_from_tracker_for_sprint(
        request=request,
        jira_http_client=jira_http_client,
        sprints_repository=sprints_repository,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )


@sprint_tasks_router.post('/pull-from-tracker', response_model=GetSprintTasksResponseSchema)
async def pull_sprint_tasks_from_tracker_view(
        request: PullSprintTasksFromTrackerRequestSchema,
        jira_http_client: Annotated[JiraHTTPClient, Depends(get_jira_http_client)],
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await pull_sprint_tasks_from_tracker(
        request=request,
        jira_http_client=jira_http_client,
        users_repository=users_repository,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )


@sprint_tasks_router.post('/push-to-tracker', response_model=GetSprintTasksResponseSchema)
async def push_sprint_tasks_to_tracker_view(
        request: PushSprintTasksToTrackerRequestSchema,
        jira_http_client: Annotated[JiraHTTPClient, Depends(get_jira_http_client)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await push_sprint_tasks_to_tracker(
        request=request,
        jira_http_client=jira_http_client,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        role_tracker_rules_repository=role_tracker_rules_repository
    )


@sprint_tasks_router.patch('/{sprint_task_id}', response_model=GetSprintTaskResponseSchema)
async def update_sprint_task_view(
        sprint_task_id: int,
        request: UpdateSprintTaskRequestSchema,
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)]
):
    return await update_sprint_task(
        request=request,
        sprint_task_id=sprint_task_id,
        users_repository=users_repository,
        sprint_tasks_repository=sprint_tasks_repository
    )


@sprint_tasks_router.delete('/{sprint_task_id}')
async def delete_sprint_task_view(
        sprint_task_id: int,
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)]
):
    return await delete_sprint_task(sprint_task_id, sprint_tasks_repository)
