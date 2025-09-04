from typing import Sequence

from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import SprintsModel, UsersModel


class SprintsRepository(BasePostgresRepository):
    model = SprintsModel

    async def get_by_id(self, sprint_id: int) -> SprintsModel | None:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.id == sprint_id,))

    async def get_by_id_full(self, sprint_id: int) -> SprintsModel:
        async with self.session_read() as session:
            return await self.model.get(
                session,
                options=(
                    selectinload(SprintsModel.users).selectinload(UsersModel.role),
                    selectinload(SprintsModel.users).selectinload(UsersModel.vacations),
                    selectinload(SprintsModel.tasks),
                ),
                clause_filter=(self.model.id == sprint_id,)
            )

    async def get_by_id_with_users(self, sprint_id: int) -> SprintsModel:
        async with self.session_read() as session:
            return await self.model.get(
                session,
                options=(selectinload(SprintsModel.users).selectinload(UsersModel.role),),
                clause_filter=(self.model.id == sprint_id,)
            )

    async def filter_with_users(self, project_id: int) -> Sequence[SprintsModel]:
        async with self.session_read() as session:
            return await self.model.filter(
                session,
                options=(selectinload(SprintsModel.users).selectinload(UsersModel.role),),
                order_by=(self.model.created_at.desc(), self.model.id.desc(),),
                clause_filter=(self.model.project_id == project_id,)
            )

    async def create(self, data: dict) -> SprintsModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, sprint_id: int, data: dict) -> SprintsModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == sprint_id,), **data)

    async def delete(self, sprint_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == sprint_id,))

    async def set_users(self, sprint_id: int, users: list[int]) -> SprintsModel:
        async with self.session_write() as session:
            await self.model.set_users(session, sprint_id, users)

        return await self.get_by_id_with_users(sprint_id)


async def get_sprints_repository() -> SprintsRepository:
    return SprintsRepository(session_factory=postgres_session_factory)
