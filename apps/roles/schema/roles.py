from pydantic import Field

from apps.roles.schema.role_tracker_rules import RoleTrackerRuleSchema
from libs.schema.base import BaseSchema


class SimpleRoleSchema(BaseSchema):
    id: int
    name: str
    hours_per_day: int
    adjustment_hours_per_sprint: int


class FullRoleSchema(SimpleRoleSchema):
    tracker_rules: list[RoleTrackerRuleSchema]


class CreateRoleRequestSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=50)
    hours_per_day: int = Field(ge=1, le=24)
    adjustment_hours_per_sprint: int


class UpdateRoleRequestSchema(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    hours_per_day: int | None = Field(ge=1, le=24, default=None)
    adjustment_hours_per_sprint: int | None


class GetRoleResponseSchema(BaseSchema):
    role: FullRoleSchema


class GetRolesResponseSchema(BaseSchema):
    roles: list[FullRoleSchema]
