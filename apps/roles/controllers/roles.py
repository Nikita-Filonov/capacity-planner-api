from apps.roles.schema.roles import (
    FullRoleSchema,
    GetRoleResponseSchema,
    GetRolesResponseSchema,
    CreateRoleRequestSchema,
    UpdateRoleRequestSchema
)
from services.postgres.repositories.roles import RolesRepository


async def get_role(role_id: int, roles_repository: RolesRepository) -> GetRoleResponseSchema:
    role = await roles_repository.get_by_id_full(role_id)
    return GetRoleResponseSchema(role=FullRoleSchema.model_validate(role))


async def get_roles(roles_repository: RolesRepository) -> GetRolesResponseSchema:
    roles = await roles_repository.filter_full()
    return GetRolesResponseSchema(roles=[FullRoleSchema.model_validate(role) for role in roles])


async def create_role(
        request: CreateRoleRequestSchema,
        roles_repository: RolesRepository
) -> GetRoleResponseSchema:
    role = await roles_repository.create(request.model_dump())
    role = await roles_repository.get_by_id_full(role.id)

    return GetRoleResponseSchema(role=FullRoleSchema.model_validate(role))


async def update_role(
        role_id: int,
        request: UpdateRoleRequestSchema,
        roles_repository: RolesRepository
) -> GetRoleResponseSchema:
    role = await roles_repository.update(role_id, request.model_dump(exclude_unset=True))
    role = await roles_repository.get_by_id_full(role.id)

    return GetRoleResponseSchema(role=FullRoleSchema.model_validate(role))


async def delete_role(role_id: int, roles_repository: RolesRepository):
    await roles_repository.delete(role_id)
