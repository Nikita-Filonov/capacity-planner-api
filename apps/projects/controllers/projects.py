from apps.projects.schema.projects import (
    ProjectSchema,
    GetProjectResponseSchema,
    GetProjectsResponseSchema,
    CreateProjectRequestSchema,
    UpdateProjectRequestSchema
)
from services.postgres.repositories.project_settings import ProjectSettingsRepository
from services.postgres.repositories.projects import ProjectsRepository


async def get_project(
        project_id: int,
        projects_repository: ProjectsRepository
) -> GetProjectResponseSchema:
    project = await projects_repository.get_by_id(project_id)
    return GetProjectResponseSchema(project=ProjectSchema.model_validate(project))


async def get_projects(projects_repository: ProjectsRepository) -> GetProjectsResponseSchema:
    projects = await projects_repository.filter()
    return GetProjectsResponseSchema(
        projects=[ProjectSchema.model_validate(project) for project in projects]
    )


async def create_project(
        request: CreateProjectRequestSchema,
        projects_repository: ProjectsRepository,
        project_settings_repository: ProjectSettingsRepository
) -> GetProjectResponseSchema:
    project = await projects_repository.create(request.model_dump())
    await project_settings_repository.create_default(project.id)

    return GetProjectResponseSchema(project=ProjectSchema.model_validate(project))


async def update_project(
        project_id: int,
        request: UpdateProjectRequestSchema,
        projects_repository: ProjectsRepository
):
    project = await projects_repository.update(project_id, request.model_dump(exclude_unset=True))
    return GetProjectResponseSchema(project=ProjectSchema.model_validate(project))


async def delete_project(project_id: int, projects_repository: ProjectsRepository) -> None:
    await projects_repository.delete(project_id)
