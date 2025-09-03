from apps.users.schema.user_vacations import (
    UserVacationSchema,
    GetUserVacationsQuerySchema,
    GetUserVacationResponseSchema,
    GetUserVacationsResponseSchema,
    CreateUserVacationRequestSchema,
    UpdateUserVacationRequestSchema
)
from services.postgres.repositories.user_vacations import UserVacationsRepository


async def get_user_vacation(
        user_vacation_id: int,
        user_vacations_repository: UserVacationsRepository
) -> GetUserVacationResponseSchema:
    vacation = await user_vacations_repository.get_by_id(user_vacation_id)
    return GetUserVacationResponseSchema(vacation=UserVacationSchema.model_validate(vacation))


async def get_user_vacations(
        query: GetUserVacationsQuerySchema,
        user_vacations_repository: UserVacationsRepository
) -> GetUserVacationsResponseSchema:
    vacations = await user_vacations_repository.filter(user_id=query.user_id)
    return GetUserVacationsResponseSchema(
        vacations=[UserVacationSchema.model_validate(vacation) for vacation in vacations]
    )


async def create_user_vacation(
        request: CreateUserVacationRequestSchema,
        user_vacations_repository: UserVacationsRepository
) -> GetUserVacationResponseSchema:
    vacation = await user_vacations_repository.create(request.model_dump())
    return GetUserVacationResponseSchema(vacation=UserVacationSchema.model_validate(vacation))


async def update_user_vacation(
        user_vacation_id: int,
        request: UpdateUserVacationRequestSchema,
        user_vacations_repository: UserVacationsRepository
):
    vacation = await user_vacations_repository.update(user_vacation_id, request.model_dump())
    return GetUserVacationResponseSchema(vacation=UserVacationSchema.model_validate(vacation))


async def delete_user_vacation(user_vacation_id: int, user_vacations_repository: UserVacationsRepository):
    await user_vacations_repository.delete(user_vacation_id)
