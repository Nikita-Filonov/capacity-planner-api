from apps.roles.schema.roles import (
    RoleSchema,
    GetRoleResponseSchema,
    GetRolesResponseSchema,
    CreateRoleRequestSchema,
    UpdateRoleRequestSchema
)
from services.postgres.repositories.roles import RolesRepository


async def get_roles(roles_repository: RolesRepository) -> GetRolesResponseSchema:
    roles = await roles_repository.filter()
    return GetRolesResponseSchema(roles=[RoleSchema.model_validate(role) for role in roles])


async def create_role(
        request: CreateRoleRequestSchema,
        roles_repository: RolesRepository
) -> GetRoleResponseSchema:
    role = await roles_repository.create(request.model_dump())
    return GetRoleResponseSchema(role=RoleSchema.model_validate(role))


async def update_role(
        role_id: int,
        request: UpdateRoleRequestSchema,
        roles_repository: RolesRepository
) -> GetRoleResponseSchema:
    role = await roles_repository.update(role_id, request.model_dump(exclude_unset=True))
    return GetRoleResponseSchema(role=RoleSchema.model_validate(role))


async def delete_role(role_id: int, roles_repository: RolesRepository):
    await roles_repository.delete(role_id)
