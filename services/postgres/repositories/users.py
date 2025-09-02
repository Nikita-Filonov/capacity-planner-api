from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import UsersModel


class UsersRepository(BasePostgresRepository):
    model = UsersModel

    async def get_by_id(self, user_id: int) -> UsersModel:
        return await self.model.get(self.session, clause_filter=(self.model.id == user_id,))

    async def get_by_id_full(self, user_id: int) -> UsersModel:
        # TODO проверить, так как теперь не везеде нуэжно подгружать роль польность, а только role_id
        return await self.model.get(
            self.session,
            options=(selectinload(self.model.role), selectinload(self.model.vacations)),
            clause_filter=(self.model.id == user_id,)
        )

    async def get_by_jira_account_id(self, jira_account_id: str) -> UsersModel:
        return await self.model.get(
            self.session, clause_filter=(self.model.jira_account_id == jira_account_id,)
        )

    async def filter_full(self) -> Sequence[UsersModel]:
        return await self.model.filter(
            self.session,
            options=(selectinload(self.model.role), selectinload(self.model.vacations)),
            order_by=(self.model.created_at.desc(), self.model.id.desc(),)
        )

    async def create(self, data: dict) -> UsersModel:
        return await self.model.create(self.session, **data)

    async def update(self, user_id: int, data: dict) -> UsersModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == user_id,), **data
        )

    async def delete(self, user_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == user_id,))


async def get_users_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> UsersRepository:
    return UsersRepository(session=session)
