from typing import Annotated

from pydantic import AfterValidator, Field

from libs.schema.base import BaseSchema
from services.trackers.tools import validate_tracker_task_ref

TaskRef = Annotated[str, AfterValidator(validate_tracker_task_ref)]


class ImportSprintTasksFromTrackerForSprintRequestSchema(BaseSchema):
    sprint_id: int
    project_id: int


class ImportSprintTasksFromTrackerForUsersRequestSchema(
    ImportSprintTasksFromTrackerForSprintRequestSchema
):
    task_ref: TaskRef = Field(min_length=1, max_length=300)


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
