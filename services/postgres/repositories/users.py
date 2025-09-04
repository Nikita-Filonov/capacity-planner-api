from typing import Sequence

from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import UsersModel


class UsersRepository(BasePostgresRepository):
    model = UsersModel

    async def get_by_id(self, user_id: int) -> UsersModel:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.id == user_id,))

    async def get_by_id_full(self, user_id: int) -> UsersModel:
        async with self.session_read() as session:
            return await self.model.get(
                session,
                options=(selectinload(self.model.role), selectinload(self.model.vacations)),
                clause_filter=(self.model.id == user_id,)
            )

    async def get_by_jira_account_id(self, jira_account_id: str) -> UsersModel:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.jira_account_id == jira_account_id,))

    async def filter_full(self) -> Sequence[UsersModel]:
        async with self.session_read() as session:
            return await self.model.filter(
                session,
                options=(selectinload(self.model.role), selectinload(self.model.vacations)),
                order_by=(self.model.created_at.desc(), self.model.id.desc(),)
            )

    async def create(self, data: dict) -> UsersModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, user_id: int, data: dict) -> UsersModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == user_id,), **data)

    async def delete(self, user_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == user_id,))


async def get_users_repository() -> UsersRepository:
    return UsersRepository(session_factory=postgres_session_factory)
