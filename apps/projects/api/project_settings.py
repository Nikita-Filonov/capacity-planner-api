from typing import Annotated

from fastapi import APIRouter, Depends

from apps.projects.controllers.project_settings import get_project_settings, update_project_settings
from apps.projects.schema.project_settings import UpdateProjectSettingsRequestSchema, GetProjectSettingsResponseSchema
from libs.routes import APIRoutes
from services.postgres.repositories.project_settings import ProjectSettingsRepository, get_project_settings_repository

project_settings_router = APIRouter(
    prefix=APIRoutes.PROJECT_SETTINGS,
    tags=[APIRoutes.PROJECT_SETTINGS.as_tag()]
)


@project_settings_router.get('/{project_id}', response_model=GetProjectSettingsResponseSchema)
async def get_project_settings_view(
        project_id: int,
        project_settings_repository: Annotated[ProjectSettingsRepository, Depends(get_project_settings_repository)]
):
    return await get_project_settings(project_id, project_settings_repository)


@project_settings_router.patch('/{project_id}', response_model=GetProjectSettingsResponseSchema)
async def update_project_settings_view(
        project_id: int,
        request: UpdateProjectSettingsRequestSchema,
        project_settings_repository: Annotated[ProjectSettingsRepository, Depends(get_project_settings_repository)]
):
    return await update_project_settings(project_id, request, project_settings_repository)
