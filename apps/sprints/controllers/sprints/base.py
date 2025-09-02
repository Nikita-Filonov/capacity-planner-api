from apps.sprints.schema.sprints.base import (
    SimpleSprintSchema,
    GetSprintsQuerySchema,
    GetSprintResponseSchema,
    GetSprintsResponseSchema,
    CreateSprintRequestSchema,
    UpdateSprintRequestSchema
)
from services.postgres.repositories.sprints import SprintsRepository


async def get_sprint(sprint_id: int, sprints_repository: SprintsRepository) -> GetSprintResponseSchema:
    sprint = await sprints_repository.get_by_id_with_users(sprint_id)
    return GetSprintResponseSchema(sprint=SimpleSprintSchema.model_validate(sprint))


async def get_sprints(
        query: GetSprintsQuerySchema,
        sprints_repository: SprintsRepository
) -> GetSprintsResponseSchema:
    sprints = await sprints_repository.filter_with_users(project_id=query.project_id)
    return GetSprintsResponseSchema(
        sprints=[SimpleSprintSchema.model_validate(sprint) for sprint in sprints]
    )


async def create_sprint(
        request: CreateSprintRequestSchema,
        sprints_repository: SprintsRepository
) -> GetSprintResponseSchema:
    sprint = await sprints_repository.create(request.model_dump(exclude={'users'}))
    sprint = await sprints_repository.set_users(sprint.id, request.users)
    return GetSprintResponseSchema(sprint=SimpleSprintSchema.model_validate(sprint))


async def update_sprint(
        sprint_id: int,
        request: UpdateSprintRequestSchema,
        sprints_repository: SprintsRepository
) -> GetSprintResponseSchema:
    sprint = await sprints_repository.update(sprint_id, request.model_dump(exclude_unset=True))
    return GetSprintResponseSchema(sprint=SimpleSprintSchema.model_validate(sprint))


async def delete_sprint(sprint_id: int, sprints_repository: SprintsRepository):
    await sprints_repository.delete(sprint_id)
