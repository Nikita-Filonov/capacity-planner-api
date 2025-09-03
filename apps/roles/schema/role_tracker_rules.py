from typing import Self

from fastapi import Query
from pydantic import Field

from apps.roles.constants.tracker_field_type import TrackerFieldType
from libs.constants.tracker import Tracker
from libs.schema.base import BaseSchema
from libs.schema.query import QuerySchema


class RoleTrackerRuleSchema(BaseSchema):
    id: int
    tracker: Tracker
    role_id: int
    tracker_field_id: str
    tracker_field_type: TrackerFieldType
    tracker_project_id: str
    tracker_project_key: str
    tracker_issue_type_id: str
    tracker_issue_type_key: str


class CreateRoleTrackerRuleRequestSchema(BaseSchema):
    tracker: Tracker = Tracker.JIRA
    role_id: int
    tracker_field_id: str = Field(min_length=1, max_length=100)
    tracker_field_type: TrackerFieldType
    tracker_project_id: str = Field(min_length=1, max_length=100)
    tracker_project_key: str = Field(min_length=1, max_length=20)
    tracker_issue_type_id: str = Field(min_length=1, max_length=100)
    tracker_issue_type_key: str = Field(min_length=1, max_length=20)


class UpdateRoleTrackerRuleRequestSchema(BaseSchema):
    tracker: Tracker | None = Tracker.JIRA
    tracker_field_id: str | None = Field(default=None, min_length=1, max_length=100)
    tracker_field_type: TrackerFieldType | None = None
    tracker_project_id: str | None = Field(default=None, min_length=1, max_length=100)
    tracker_project_key: str | None = Field(default=None, min_length=1, max_length=20)
    tracker_issue_type_id: str | None = Field(default=None, min_length=1, max_length=100)
    tracker_issue_type_key: str | None = Field(default=None, min_length=1, max_length=20)


class GetRoleTrackerRulesQuerySchema(QuerySchema):
    role_id: int

    @classmethod
    def as_query(cls, role_id: int = Query(alias="roleId")) -> Self:
        return GetRoleTrackerRulesQuerySchema(role_id=role_id)


class GetRoleTrackerRulesResponseSchema(BaseSchema):
    rules: list[RoleTrackerRuleSchema]


class GetRoleTrackerRuleResponseSchema(BaseSchema):
    rule: RoleTrackerRuleSchema
