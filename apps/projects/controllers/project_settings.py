from apps.projects.schema.project_settings import (
    ProjectSettingsSchema,
    GetProjectSettingsResponseSchema,
    UpdateProjectSettingsRequestSchema
)
from services.postgres.repositories.project_settings import ProjectSettingsRepository


async def get_project_settings(
        project_id: int,
        project_settings_repository: ProjectSettingsRepository
) -> GetProjectSettingsResponseSchema:
    settings = await project_settings_repository.get_by_project_id(project_id)
    if not settings:
        settings = await project_settings_repository.create_default(project_id)

    return GetProjectSettingsResponseSchema(settings=ProjectSettingsSchema.model_validate(settings))


async def update_project_settings(
        project_id: int,
        request: UpdateProjectSettingsRequestSchema,
        project_settings_repository: ProjectSettingsRepository
) -> GetProjectSettingsResponseSchema:
    settings = await project_settings_repository.update(
        project_id, request.model_dump(mode='json', exclude_unset=True)
    )
    return GetProjectSettingsResponseSchema(settings=ProjectSettingsSchema.model_validate(settings))
