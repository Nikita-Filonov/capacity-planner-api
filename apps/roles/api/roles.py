from typing import Annotated

from fastapi import APIRouter, Depends

from apps.roles.controllers.roles import get_role, get_roles, create_role, update_role, delete_role
from apps.roles.schema.roles import (
    GetRoleResponseSchema,
    GetRolesResponseSchema,
    CreateRoleRequestSchema,
    UpdateRoleRequestSchema,
)
from libs.routes import APIRoutes
from services.postgres.repositories.roles import RolesRepository, get_roles_repository

roles_router = APIRouter(
    prefix=APIRoutes.ROLES,
    tags=[APIRoutes.ROLES.as_tag()]
)


@roles_router.get('/{role_id}', response_model=GetRoleResponseSchema)
async def get_role_view(role_id: int, roles_repository: Annotated[RolesRepository, Depends(get_roles_repository)]):
    return await get_role(role_id, roles_repository)


@roles_router.get('', response_model=GetRolesResponseSchema)
async def get_roles_view(roles_repository: Annotated[RolesRepository, Depends(get_roles_repository)]):
    return await get_roles(roles_repository)


@roles_router.post('', response_model=GetRoleResponseSchema)
async def create_role_view(
        request: CreateRoleRequestSchema,
        roles_repository: Annotated[RolesRepository, Depends(get_roles_repository)]
):
    return await create_role(request, roles_repository)


@roles_router.patch('/{role_id}', response_model=GetRoleResponseSchema)
async def update_role_view(
        role_id: int,
        request: UpdateRoleRequestSchema,
        roles_repository: Annotated[RolesRepository, Depends(get_roles_repository)]
):
    return await update_role(role_id, request, roles_repository)


@roles_router.delete('/{role_id}')
async def delete_role_view(
        role_id: int,
        roles_repository: Annotated[RolesRepository, Depends(get_roles_repository)]
):
    return await delete_role(role_id, roles_repository)
