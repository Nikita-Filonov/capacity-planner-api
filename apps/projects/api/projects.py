from typing import Annotated

from fastapi import APIRouter, Depends

from apps.projects.controllers.projects import (
    get_project,
    get_projects,
    create_project,
    update_project,
    delete_project
)
from apps.projects.schema.projects import (
    GetProjectResponseSchema,
    GetProjectsResponseSchema,
    CreateProjectRequestSchema,
    UpdateProjectRequestSchema
)
from libs.routes import APIRoutes
from services.postgres.repositories.project_settings import ProjectSettingsRepository, get_project_settings_repository
from services.postgres.repositories.projects import ProjectsRepository, get_projects_repository

projects_router = APIRouter(
    prefix=APIRoutes.PROJECTS,
    tags=[APIRoutes.PROJECTS.as_tag()]
)


@projects_router.get('/{project_id}', response_model=GetProjectResponseSchema)
async def get_project_view(
        project_id: int,
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)]
):
    return await get_project(project_id, projects_repository)


@projects_router.get('', response_model=GetProjectsResponseSchema)
async def get_projects_view(
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)]
):
    return await get_projects(projects_repository)


@projects_router.post('', response_model=GetProjectResponseSchema)
async def create_project_view(
        request: CreateProjectRequestSchema,
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)],
        project_settings_repository: Annotated[ProjectSettingsRepository, Depends(get_project_settings_repository)]
):
    return await create_project(request, projects_repository, project_settings_repository)


@projects_router.patch('/{project_id}', response_model=GetProjectResponseSchema)
async def update_project_view(
        project_id: int,
        request: UpdateProjectRequestSchema,
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)]
):
    return await update_project(project_id, request, projects_repository)


@projects_router.delete('/{project_id}')
async def delete_project_view(
        project_id: int,
        projects_repository: Annotated[ProjectsRepository, Depends(get_projects_repository)]
):
    return await delete_project(project_id, projects_repository)
