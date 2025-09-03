from apps.users.schema.users import (
    FullUserSchema,
    GetUserResponseSchema,
    GetUsersResponseSchema,
    CreateUserRequestSchema,
    UpdateUserRequestSchema
)
from services.postgres.repositories.users import UsersRepository


async def get_user(user_id: int, users_repository: UsersRepository) -> GetUserResponseSchema:
    user = await users_repository.get_by_id_full(user_id)
    return GetUserResponseSchema(user=FullUserSchema.model_validate(user))


async def get_users(users_repository: UsersRepository) -> GetUsersResponseSchema:
    users = await users_repository.filter_full()
    return GetUsersResponseSchema(users=[FullUserSchema.model_validate(user) for user in users])


async def create_user(
        request: CreateUserRequestSchema,
        users_repository: UsersRepository
) -> GetUserResponseSchema:
    user = await users_repository.create(request.model_dump())
    user = await users_repository.get_by_id_full(user.id)

    return GetUserResponseSchema(user=FullUserSchema.model_validate(user))


async def update_user(
        user_id: int,
        request: UpdateUserRequestSchema,
        users_repository: UsersRepository
) -> GetUserResponseSchema:
    user = await users_repository.update(user_id, request.model_dump(exclude_unset=True))
    user = await users_repository.get_by_id_full(user.id)

    return GetUserResponseSchema(user=FullUserSchema.model_validate(user))


async def delete_user(user_id: int, users_repository: UsersRepository):
    await users_repository.delete(user_id)
