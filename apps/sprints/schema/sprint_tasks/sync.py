from libs.schema.base import BaseSchema


class ImportSprintTasksFromTrackerForSprintRequestSchema(BaseSchema):
    sprint_id: int
    project_id: int


class ImportSprintTasksFromTrackerForUsersRequestSchema(
    ImportSprintTasksFromTrackerForSprintRequestSchema
):
    task_ref: str


class ImportSprintTaskFromTrackerForUserRequestSchema(
    ImportSprintTasksFromTrackerForUsersRequestSchema
):
    user_id: int


class PullSprintTasksFromTrackerRequestSchema(BaseSchema):
    user_id: int | None = None
    sprint_id: int
    project_id: int


class PushSprintTasksToTrackerRequestSchema(PullSprintTasksFromTrackerRequestSchema):
    pass
