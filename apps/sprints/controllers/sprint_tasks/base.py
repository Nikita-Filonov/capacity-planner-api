from fastapi import HTTPException, status

from apps.sprints.schema.sprint_tasks.base import (
    SprintTaskSchema,
    GetSprintTasksQuerySchema,
    GetSprintTaskResponseSchema,
    GetSprintTasksResponseSchema,
    CreateSprintTaskRequestSchema,
    UpdateSprintTaskRequestSchema
)
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.postgres.repositories.users import UsersRepository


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
    task = await sprint_tasks_repository.get(
        key=request.key,
        tracker=request.tracker,
        user_id=request.user_id,
        sprint_id=request.sprint_id
    )
    if task:
        raise HTTPException(
            detail=f'Sprint task "{request.key}" already exists for this user',
            status_code=status.HTTP_409_CONFLICT,
        )

    task = await sprint_tasks_repository.create(request.model_dump())
    return GetSprintTaskResponseSchema(task=SprintTaskSchema.model_validate(task))


async def update_sprint_task(
        sprint_task_id: int,
        request: UpdateSprintTaskRequestSchema,
        users_repository: UsersRepository,
        sprint_tasks_repository: SprintTasksRepository
) -> GetSprintTaskResponseSchema:
    task = await sprint_tasks_repository.get_by_id_with_user(sprint_task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint task not found")

    if request.user_id:
        new_user = await users_repository.get_by_id(request.user_id)
        if not new_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if task.user.role_id != new_user.role_id:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Cannot move sprint task to a user with a different role",
            )

    task = await sprint_tasks_repository.update(sprint_task_id, request.model_dump(exclude_unset=True))
    return GetSprintTaskResponseSchema(task=SprintTaskSchema.model_validate(task))


async def delete_sprint_task(sprint_task_id: int, sprint_tasks_repository: SprintTasksRepository):
    await sprint_tasks_repository.delete(sprint_task_id)
