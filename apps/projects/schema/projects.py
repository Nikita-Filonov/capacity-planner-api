from pydantic import Field

from libs.constants.tracker import Tracker
from libs.schema.base import BaseSchema


class ProjectSchema(BaseSchema):
    id: int
    name: str
    tracker: Tracker
    tracker_project_id: str


class GetProjectResponseSchema(BaseSchema):
    project: ProjectSchema


class GetProjectsResponseSchema(BaseSchema):
    projects: list[ProjectSchema]


class CreateProjectRequestSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=100)
    tracker: Tracker
    tracker_project_id: str = Field(min_length=1, max_length=20)


class UpdateProjectRequestSchema(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    tracker: Tracker | None = None
    tracker_project_id: str | None = Field(default=None, min_length=1, max_length=20)
