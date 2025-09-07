from datetime import date
from typing import Self

from fastapi import Query
from pydantic import Field, model_validator

from apps.users.schema.users import SimpleUserSchema, FullUserSchema
from libs.schema.base import BaseSchema
from libs.schema.query import QuerySchema


class SimpleSprintSchema(BaseSchema):
    id: int
    name: str
    users: list[SimpleUserSchema]
    end_date: date
    start_date: date


class FullSprintSchema(SimpleSprintSchema):
    users: list[FullUserSchema]


class CreateSprintRequestSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=100)
    users: list[int]
    end_date: date
    start_date: date
    project_id: int

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.start_date > self.end_date:
            raise ValueError("Start date must be before or equal to end date")

        return self


class UpdateSprintRequestSchema(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    end_date: date | None = None
    start_date: date | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if (self.start_date and self.end_date) and (self.start_date > self.end_date):
            raise ValueError("Start date must be before or equal to end date")

        return self


class GetSprintResponseSchema(BaseSchema):
    sprint: SimpleSprintSchema


class GetSprintsQuerySchema(QuerySchema):
    project_id: int

    @classmethod
    def as_query(cls, project_id: int = Query(alias="projectId")) -> Self:
        return GetSprintsQuerySchema(project_id=project_id)


class GetSprintsResponseSchema(BaseSchema):
    sprints: list[SimpleSprintSchema]
