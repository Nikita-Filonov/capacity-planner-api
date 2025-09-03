from pydantic import Field

from apps.roles.schema.roles import SimpleRoleSchema
from apps.users.schema.user_vacations import UserVacationSchema
from libs.schema.base import BaseSchema


class SimpleUserSchema(BaseSchema):
    id: int
    role: SimpleRoleSchema
    slack_id: str
    username: str
    jira_account_id: str


class FullUserSchema(SimpleUserSchema):
    vacations: list[UserVacationSchema]


class CreateUserRequestSchema(BaseSchema):
    role_id: int
    slack_id: str = Field(default=None, min_length=1, max_length=100)
    username: str = Field(min_length=1, max_length=100)
    jira_account_id: str = Field(default=None, min_length=1, max_length=100)


class UpdateUserRequestSchema(BaseSchema):
    role_id: int | None = None
    slack_id: str | None = Field(default=None, min_length=1, max_length=100)
    username: str | None = Field(default=None, min_length=1, max_length=100)
    jira_account_id: str | None = Field(default=None, min_length=1, max_length=100)


class GetUserResponseSchema(BaseSchema):
    user: FullUserSchema


class GetUsersResponseSchema(BaseSchema):
    users: list[FullUserSchema]
