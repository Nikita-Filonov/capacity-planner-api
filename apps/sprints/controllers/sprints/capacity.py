from apps.sprints.schema.sprints.capacity import (
    SprintCapacitySchema,
    GetSprintCapacityResponseSchema
)
from libs.core.dates import get_working_days, get_overlap_days
from services.postgres.models import SprintsModel
from services.postgres.repositories.sprints import SprintsRepository


def build_sprint_capacity_response(sprint: SprintsModel) -> GetSprintCapacityResponseSchema:
    sprint_working_days = get_working_days(sprint.start_date, sprint.end_date)

    total_sprint_capacity = SprintCapacitySchema(plan=0, fact=0)
    sprint_capacity_by_user: dict[int, SprintCapacitySchema] = {}
    for user in sprint.users:
        fact = sum(task.estimate for task in sprint.tasks if task.user_id == user.id)

        vacation_days = sum(
            get_overlap_days(
                start_left=vacation.start_date,
                end_left=vacation.end_date,
                start_right=sprint.start_date,
                end_right=sprint.end_date
            )
            for vacation in user.vacations
        )

        plan = max(
            sprint_working_days * user.role.hours_per_day
            + user.role.adjustment_hours_per_sprint
            - vacation_days * user.role.hours_per_day,
            0
        )

        sprint_capacity_by_user[user.id] = SprintCapacitySchema(plan=plan, fact=fact)

        total_sprint_capacity.plan += plan
        total_sprint_capacity.fact += fact

    return GetSprintCapacityResponseSchema(
        total_sprint_capacity=total_sprint_capacity,
        sprint_capacity_by_user=sprint_capacity_by_user,
    )


async def get_sprint_capacity(
        sprint_id: int,
        sprints_repository: SprintsRepository
) -> GetSprintCapacityResponseSchema:
    sprint = await sprints_repository.get_by_id_full(sprint_id)
    return build_sprint_capacity_response(sprint)
