from datetime import date
from typing import Self

from fastapi import Query

from apps.users.constants.user_vacation_reason import UserVacationReason
from libs.schema.base import BaseSchema
from libs.schema.query import QuerySchema


class UserVacationSchema(BaseSchema):
    id: int
    reason: UserVacationReason
    user_id: int
    end_date: date
    start_date: date


class CreateUserVacationRequestSchema(BaseSchema):
    reason: UserVacationReason
    user_id: int
    end_date: date
    start_date: date


class UpdateUserVacationRequestSchema(BaseSchema):
    reason: UserVacationReason
    end_date: date
    start_date: date


class GetUserVacationsQuerySchema(QuerySchema):
    user_id: int

    @classmethod
    def as_query(cls, user_id: int = Query(alias="userId")) -> Self:
        return GetUserVacationsQuerySchema(user_id=user_id)


class GetUserVacationResponseSchema(QuerySchema):
    vacation: UserVacationSchema


class GetUserVacationsResponseSchema(QuerySchema):
    vacations: list[UserVacationSchema]
