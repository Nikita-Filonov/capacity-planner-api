from typing import Annotated

from fastapi import APIRouter, Depends

from apps.sprints.controllers.sprints.base import (
    get_sprint,
    get_sprints,
    update_sprint,
    create_sprint,
    delete_sprint
)
from apps.sprints.controllers.sprints.capacity import get_sprint_capacity
from apps.sprints.controllers.sprints.notifications.base import publish_sprint_capacity_report
from apps.sprints.controllers.sprints.users import set_sprint_users
from apps.sprints.schema.sprints.base import (
    GetSprintsQuerySchema,
    GetSprintResponseSchema,
    GetSprintsResponseSchema,
    CreateSprintRequestSchema,
    UpdateSprintRequestSchema,
)
from apps.sprints.schema.sprints.capacity import GetSprintCapacityResponseSchema
from apps.sprints.schema.sprints.notifications import PublishSprintCapacityReportRequestSchema
from apps.sprints.schema.sprints.users import SetSprintUsersRequestSchema
from libs.routes import APIRoutes
from services.postgres.repositories.project_settings import ProjectSettingsRepository, get_project_settings_repository
from services.postgres.repositories.projects import ProjectsRepository, get_projects_repository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, get_sprint_tasks_repository
from services.postgres.repositories.sprints import SprintsRepository, get_sprints_repository
from services.slack.client.base import get_slack_http_client, SlackHTTPClient

sprints_router = APIRouter(
    prefix=APIRoutes.SPRINTS,
    tags=[APIRoutes.SPRINTS.as_tag()]
)


@sprints_router.get('/{sprint_id}', response_model=GetSprintResponseSchema)
async def get_sprint_view(
        sprint_id: int,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await get_sprint(sprint_id, sprints_repository)


@sprints_router.put('/{sprint_id}/users', response_model=GetSprintResponseSchema)
async def set_sprint_users_view(
        sprint_id: int,
        request: SetSprintUsersRequestSchema,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await set_sprint_users(sprint_id, request, sprints_repository)


@sprints_router.get('/{sprint_id}/capacity', response_model=GetSprintCapacityResponseSchema)
async def get_sprint_capacity_view(
        sprint_id: int,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await get_sprint_capacity(sprint_id, sprints_repository)


@sprints_router.post('/{sprint_id}/publish-capacity-report')
async def publish_sprint_capacity_report_view(
        sprint_id: int,
        request: PublishSprintCapacityReportRequestSchema,
        slack_http_client: Annotated[SlackHTTPClient, Depends(get_slack_http_client)],
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)],
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        sprint_tasks_repository: Annotated[SprintTasksRepository, Depends(get_sprint_tasks_repository)],
        project_settings_repository: Annotated[ProjectSettingsRepository, Depends(get_project_settings_repository)]
):
    return await publish_sprint_capacity_report(
        sprint_id=sprint_id,
        request=request,
        slack_http_client=slack_http_client,
        sprints_repository=sprints_repository,
        projects_repository=projects_repository,
        sprint_tasks_repository=sprint_tasks_repository,
        project_settings_repository=project_settings_repository
    )


@sprints_router.get('', response_model=GetSprintsResponseSchema)
async def get_sprints_view(
        query: Annotated[GetSprintsQuerySchema, Depends(GetSprintsQuerySchema.as_query)],
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await get_sprints(query, sprints_repository)


@sprints_router.post('', response_model=GetSprintResponseSchema)
async def create_sprint_view(
        request: CreateSprintRequestSchema,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await create_sprint(request, sprints_repository)


@sprints_router.patch('/{sprint_id}', response_model=GetSprintResponseSchema)
async def update_sprint_view(
        sprint_id: int,
        request: UpdateSprintRequestSchema,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await update_sprint(sprint_id, request, sprints_repository)


@sprints_router.delete('/{sprint_id}')
async def delete_sprint_view(
        sprint_id: int,
        sprints_repository: Annotated[SprintsRepository, Depends(get_sprints_repository)]
):
    return await delete_sprint(sprint_id, sprints_repository)
