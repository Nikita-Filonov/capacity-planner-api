from apps.sprints.schema.sprints.base import GetSprintResponseSchema, SimpleSprintSchema
from apps.sprints.schema.sprints.users import SetSprintUsersRequestSchema
from services.postgres.repositories.sprints import SprintsRepository


async def set_sprint_users(
        sprint_id: int,
        request: SetSprintUsersRequestSchema,
        sprints_repository: SprintsRepository
) -> GetSprintResponseSchema:
    sprint = await sprints_repository.set_users(users=request.users, sprint_id=sprint_id)
    return GetSprintResponseSchema(sprint=SimpleSprintSchema.model_validate(sprint))
