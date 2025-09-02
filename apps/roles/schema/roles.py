from pydantic import Field

from libs.schema.base import BaseSchema


class RoleSchema(BaseSchema):
    id: int
    name: str
    hours_per_day: int
    adjustment_hours_per_sprint: int


class CreateRoleRequestSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=50)
    hours_per_day: int
    adjustment_hours_per_sprint: int


class UpdateRoleRequestSchema(BaseSchema):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    hours_per_day: int | None = None
    adjustment_hours_per_sprint: int | None


class GetRoleResponseSchema(BaseSchema):
    role: RoleSchema


class GetRolesResponseSchema(BaseSchema):
    roles: list[RoleSchema]
