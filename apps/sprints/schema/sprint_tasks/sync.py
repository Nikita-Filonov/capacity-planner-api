from libs.schema.base import BaseSchema


class ImportSprintTaskFromTrackerRequestSchema(BaseSchema):
    user_id: int
    task_ref: str
    sprint_id: int
    project_id: int


class PullSprintTasksFromTrackerRequestSchema(BaseSchema):
    user_id: int | None = None
    sprint_id: int
    project_id: int


class PushSprintTasksToTrackerRequestSchema(PullSprintTasksFromTrackerRequestSchema):
    pass
