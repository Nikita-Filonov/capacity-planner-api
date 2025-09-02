from typing import Self

from fastapi import Query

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
    tracker_field_id: str
    tracker_field_type: TrackerFieldType
    tracker_project_id: str
    tracker_project_key: str
    tracker_issue_type_id: str
    tracker_issue_type_key: str


class UpdateRoleTrackerRuleRequestSchema(BaseSchema):
    tracker: Tracker | None = Tracker.JIRA
    tracker_field_id: str | None = None
    tracker_field_type: TrackerFieldType | None = None
    tracker_project_id: str | None = None
    tracker_project_key: str | None = None
    tracker_issue_type_id: str | None = None
    tracker_issue_type_key: str | None = None


class GetRoleTrackerRulesQuerySchema(QuerySchema):
    role_id: int

    @classmethod
    def as_query(cls, role_id: int = Query(alias="roleId")) -> Self:
        return GetRoleTrackerRulesQuerySchema(role_id=role_id)


class GetRoleTrackerRulesResponseSchema(BaseSchema):
    rules: list[RoleTrackerRuleSchema]


class GetRoleTrackerRuleResponseSchema(BaseSchema):
    rule: RoleTrackerRuleSchema
