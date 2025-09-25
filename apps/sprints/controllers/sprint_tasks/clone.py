from apps.sprints.schema.sprint_tasks.base import GetSprintTasksResponseSchema, SprintTaskSchema
from apps.sprints.schema.sprint_tasks.clone import CloneSprintTasksRequestSchema
from services.postgres.repositories.sprint_tasks import SprintTasksRepository, CreateSprintTaskDict


async def clone_sprint_tasks(
        request: CloneSprintTasksRequestSchema,
        sprint_tasks_repository: SprintTasksRepository
) -> GetSprintTasksResponseSchema:
    source_sprint_tasks = await sprint_tasks_repository.filter(
        user_id=request.source_user_id,
        sprint_id=request.source_sprint_id
    )

    for source_sprint_task in source_sprint_tasks:
        await sprint_tasks_repository.create(
            CreateSprintTaskDict(
                key=source_sprint_task.key,
                name=source_sprint_task.name,
                units=source_sprint_task.units,
                tracker=source_sprint_task.tracker,
                user_id=request.destination_user_id,
                estimate=source_sprint_task.estimate,
                sprint_id=request.destination_sprint_id,
                important=source_sprint_task.important
            )
        )

    destination_sprint_tasks = await sprint_tasks_repository.filter(sprint_id=request.destination_sprint_id)

    return GetSprintTasksResponseSchema(
        tasks=[SprintTaskSchema.model_validate(task) for task in destination_sprint_tasks]
    )
