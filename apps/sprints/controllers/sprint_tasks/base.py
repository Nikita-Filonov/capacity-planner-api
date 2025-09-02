from apps.sprints.schema.sprint_tasks.base import (
    SprintTaskSchema,
    GetSprintTasksQuerySchema,
    GetSprintTaskResponseSchema,
    GetSprintTasksResponseSchema,
    CreateSprintTaskRequestSchema,
    UpdateSprintTaskRequestSchema
)
from services.postgres.repositories.sprint_tasks import SprintTasksRepository


async def get_sprint_tasks(
        query: GetSprintTasksQuerySchema,
        sprint_tasks_repository: SprintTasksRepository
) -> GetSprintTasksResponseSchema:
    tasks = await sprint_tasks_repository.filter(user_id=query.user_id, sprint_id=query.sprint_id)
    return GetSprintTasksResponseSchema(
        tasks=[SprintTaskSchema.model_validate(task) for task in tasks]
    )


async def create_sprint_task(
        request: CreateSprintTaskRequestSchema,
        sprint_tasks_repository: SprintTasksRepository
) -> GetSprintTaskResponseSchema:
    # TODO check if sprint task already exists
    task = await sprint_tasks_repository.create(request.model_dump())
    return GetSprintTaskResponseSchema(task=SprintTaskSchema.model_validate(task))


async def update_sprint_task(
        sprint_task_id: int,
        request: UpdateSprintTaskRequestSchema,
        sprint_tasks_repository: SprintTasksRepository
) -> GetSprintTaskResponseSchema:
    task = await sprint_tasks_repository.update(sprint_task_id, request.model_dump(exclude_unset=True))
    return GetSprintTaskResponseSchema(task=SprintTaskSchema.model_validate(task))


async def delete_sprint_task(sprint_task_id: int, sprint_tasks_repository: SprintTasksRepository):
    await sprint_tasks_repository.delete(sprint_task_id)
