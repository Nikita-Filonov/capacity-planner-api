from typing import Sequence

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import UserVacationsModel


class UserVacationsRepository(BasePostgresRepository):
    model = UserVacationsModel

    async def get_by_id(self, user_vacation_id: int) -> UserVacationsModel | None:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.id == user_vacation_id,))

    async def filter(self, user_id: int) -> Sequence[UserVacationsModel]:
        async with self.session_read() as session:
            return await self.model.filter(
                session,
                order_by=(self.model.created_at.desc(), self.model.id.desc(),),
                clause_filter=(self.model.user_id == user_id,)
            )

    async def create(self, data: dict) -> UserVacationsModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, user_vacation_id: int, data: dict) -> UserVacationsModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == user_vacation_id,), **data)

    async def delete(self, user_vacation_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == user_vacation_id,))


async def get_user_vacations_repository() -> UserVacationsRepository:
    return UserVacationsRepository(session_factory=postgres_session_factory)
