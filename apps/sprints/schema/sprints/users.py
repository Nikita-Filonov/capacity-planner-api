from libs.schema.base import BaseSchema


class SetSprintUsersRequestSchema(BaseSchema):
    users: list[int]
