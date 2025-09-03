from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import UserVacationsModel


class UserVacationsRepository(BasePostgresRepository):
    model = UserVacationsModel

    async def get_by_id(self, user_vacation_id: int) -> UserVacationsModel | None:
        return await self.model.get(self.session, clause_filter=(self.model.id == user_vacation_id,))

    async def filter(self, user_id: int) -> Sequence[UserVacationsModel]:
        return await self.model.filter(
            self.session,
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            clause_filter=(self.model.user_id == user_id,)
        )

    async def create(self, data: dict) -> UserVacationsModel:
        return await self.model.create(self.session, **data)

    async def update(self, user_vacation_id: int, data: dict) -> UserVacationsModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == user_vacation_id,), **data
        )

    async def delete(self, user_vacation_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == user_vacation_id,))


async def get_user_vacations_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> UserVacationsRepository:
    return UserVacationsRepository(session=session)
