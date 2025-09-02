from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import SprintsModel, UsersModel


class SprintsRepository(BasePostgresRepository):
    model = SprintsModel

    async def get_by_id_full(self, sprint_id: int) -> SprintsModel:
        return await self.model.get(
            self.session,
            options=(
                selectinload(SprintsModel.users).selectinload(UsersModel.role),
                selectinload(SprintsModel.users).selectinload(UsersModel.vacations),
                selectinload(SprintsModel.tasks),
            ),
            clause_filter=(self.model.id == sprint_id,)
        )

    async def get_by_id_with_users(self, sprint_id: int) -> SprintsModel:
        return await self.model.get(
            self.session,
            options=(selectinload(SprintsModel.users).selectinload(UsersModel.role),),
            clause_filter=(self.model.id == sprint_id,)
        )

    async def filter_with_users(self, project_id: int) -> Sequence[SprintsModel]:
        return await self.model.filter(
            self.session,
            options=(selectinload(SprintsModel.users).selectinload(UsersModel.role),),
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            clause_filter=(self.model.project_id == project_id,)
        )

    async def create(self, data: dict) -> SprintsModel:
        return await self.model.create(self.session, **data)

    async def update(self, sprint_id: int, data: dict) -> SprintsModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == sprint_id,), **data
        )

    async def delete(self, sprint_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == sprint_id,))

    async def set_users(self, sprint_id: int, users: list[int]) -> SprintsModel:
        await self.model.set_users(self.session, sprint_id, users)
        return await self.get_by_id_with_users(sprint_id)


async def get_sprints_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> SprintsRepository:
    return SprintsRepository(session=session)
