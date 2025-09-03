from typing import Annotated

from fastapi import APIRouter, Depends

from apps.users.controllers.user_vacations import (
    get_user_vacation,
    get_user_vacations,
    create_user_vacation,
    update_user_vacation,
    delete_user_vacation
)
from apps.users.schema.user_vacations import (
    GetUserVacationsQuerySchema,
    GetUserVacationResponseSchema,
    GetUserVacationsResponseSchema,
    UpdateUserVacationRequestSchema,
    CreateUserVacationRequestSchema
)
from libs.routes import APIRoutes
from services.postgres.repositories.user_vacations import UserVacationsRepository, get_user_vacations_repository

user_vacations_router = APIRouter(
    prefix=APIRoutes.USER_VACATIONS,
    tags=[APIRoutes.USER_VACATIONS.as_tag()]
)


@user_vacations_router.get('/{user_vacation_id}', response_model=GetUserVacationResponseSchema)
async def get_user_vacations_view(
        user_vacation_id: int,
        user_vacations_repository: Annotated[UserVacationsRepository, Depends(get_user_vacations_repository)]
):
    return await get_user_vacation(user_vacation_id, user_vacations_repository)


@user_vacations_router.get('', response_model=GetUserVacationsResponseSchema)
async def get_user_vacations_view(
        query: Annotated[GetUserVacationsQuerySchema, Depends(GetUserVacationsQuerySchema.as_query)],
        user_vacations_repository: Annotated[UserVacationsRepository, Depends(get_user_vacations_repository)]
):
    return await get_user_vacations(query, user_vacations_repository)


@user_vacations_router.post('', response_model=GetUserVacationResponseSchema)
async def create_user_vacation_view(
        request: CreateUserVacationRequestSchema,
        user_vacations_repository: Annotated[UserVacationsRepository, Depends(get_user_vacations_repository)]
):
    return await create_user_vacation(request, user_vacations_repository)


@user_vacations_router.patch('/{user_vacation_id}', response_model=GetUserVacationResponseSchema)
async def update_user_vacation_view(
        user_vacation_id: int,
        request: UpdateUserVacationRequestSchema,
        user_vacations_repository: Annotated[UserVacationsRepository, Depends(get_user_vacations_repository)]
):
    return await update_user_vacation(user_vacation_id, request, user_vacations_repository)


@user_vacations_router.delete('/{user_id}')
async def delete_user_vacation_view(
        user_id: int,
        user_vacations_repository: Annotated[UserVacationsRepository, Depends(get_user_vacations_repository)]
):
    return await delete_user_vacation(user_id, user_vacations_repository)
