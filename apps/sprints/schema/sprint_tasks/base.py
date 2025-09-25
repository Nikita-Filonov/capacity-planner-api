from typing import Self

from fastapi import Query
from pydantic import Field, computed_field

from libs.constants.time_unit import TimeUnit
from libs.constants.tracker import Tracker
from libs.schema.base import BaseSchema
from libs.schema.query import QuerySchema
from services.trackers.tools import build_tracker_task_url


class SprintTaskSchema(BaseSchema):
    id: int
    key: str
    name: str | None = None
    units: TimeUnit
    tracker: Tracker
    user_id: int
    estimate: float
    sprint_id: int
    important: bool

    @computed_field
    @property
    def url(self) -> str:
        return build_tracker_task_url(self.key, self.tracker)


class CreateSprintTaskRequestSchema(BaseSchema):
    key: str = Field(min_length=1, max_length=100)
    name: str | None = Field(default=None, min_length=1, max_length=300)
    units: TimeUnit = TimeUnit.HOURS
    tracker: Tracker = Tracker.JIRA
    user_id: int
    estimate: float = Field(gt=0)
    sprint_id: int
    important: bool


class UpdateSprintTaskRequestSchema(BaseSchema):
    key: str | None = Field(default=None, min_length=1, max_length=100)
    name: str | None = Field(default=None, min_length=1, max_length=300)
    user_id: int | None = None
    estimate: float | None = Field(gt=0, default=None)
    important: bool | None = None


class GetSprintTaskResponseSchema(BaseSchema):
    task: SprintTaskSchema


class GetSprintTasksQuerySchema(QuerySchema):
    user_id: int | None = None
    sprint_id: int

    @classmethod
    def as_query(
            cls,
            user_id: int | None = Query(alias="userId", default=None),
            sprint_id: int = Query(alias="sprintId")
    ) -> Self:
        return GetSprintTasksQuerySchema(user_id=user_id, sprint_id=sprint_id)


class GetSprintTasksResponseSchema(BaseSchema):
    tasks: list[SprintTaskSchema]
