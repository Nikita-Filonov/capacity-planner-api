from typing import Annotated

from fastapi import APIRouter, Depends

from apps.users.controllers.users import get_user, get_users, create_user, update_user, delete_user
from apps.users.schema.users import (
    GetUserResponseSchema,
    GetUsersResponseSchema,
    CreateUserRequestSchema,
    UpdateUserRequestSchema,
)
from libs.routes import APIRoutes
from services.postgres.repositories.users import get_users_repository, UsersRepository

users_router = APIRouter(
    prefix=APIRoutes.USERS,
    tags=[APIRoutes.USERS.as_tag()]
)


@users_router.get('/{user_id}', response_model=GetUserResponseSchema)
async def get_user_view(user_id: int, users_repository: Annotated[UsersRepository, Depends(get_users_repository)]):
    return await get_user(user_id, users_repository)


@users_router.get('', response_model=GetUsersResponseSchema)
async def get_users_view(users_repository: Annotated[UsersRepository, Depends(get_users_repository)]):
    return await get_users(users_repository)


@users_router.post('', response_model=GetUserResponseSchema)
async def create_user_view(
        request: CreateUserRequestSchema,
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)]
):
    return await create_user(request, users_repository)


@users_router.patch('/{user_id}', response_model=GetUserResponseSchema)
async def update_user_view(
        user_id: int,
        request: UpdateUserRequestSchema,
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)]
):
    return await update_user(user_id, request, users_repository)


@users_router.delete('/{user_id}')
async def delete_user_view(
        user_id: int,
        users_repository: Annotated[UsersRepository, Depends(get_users_repository)]
):
    return await delete_user(user_id, users_repository)
