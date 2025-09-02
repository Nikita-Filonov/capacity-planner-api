from typing import Annotated, Sequence, TypedDict

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from libs.constants.time_unit import TimeUnit
from libs.constants.tracker import Tracker
from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import SprintTasksModel


class CreateSprintTaskDict(TypedDict):
    key: str
    units: TimeUnit
    tracker: Tracker
    user_id: int
    estimate: float
    sprint_id: int


class UpdateSprintTaskDict(TypedDict, total=False):
    key: str
    user_id: int
    estimate: float


class SprintTasksRepository(BasePostgresRepository):
    model = SprintTasksModel

    async def filter(
            self,
            user_id: int | None = None,
            sprint_id: int | None = None
    ) -> Sequence[SprintTasksModel]:
        filters = ()
        if user_id:
            filters += (self.model.user_id == user_id,)

        if sprint_id:
            filters += (self.model.sprint_id == sprint_id,)

        return await self.model.filter(
            self.session,
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            clause_filter=filters
        )

    async def filter_full(
            self,
            user_id: int | None = None,
            sprint_id: int | None = None
    ) -> Sequence[SprintTasksModel]:
        filters = ()
        if user_id:
            filters += (self.model.user_id == user_id,)

        if sprint_id:
            filters += (self.model.sprint_id == sprint_id,)

        return await self.model.filter(
            self.session,
            options=(
                selectinload(SprintTasksModel.user),
                selectinload(SprintTasksModel.sprint),
            ),
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            clause_filter=filters
        )

    async def create(self, data: CreateSprintTaskDict) -> SprintTasksModel:
        return await self.model.create(self.session, **data)

    async def update(self, sprint_task_id: int, data: UpdateSprintTaskDict) -> SprintTasksModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == sprint_task_id,), **data
        )

    async def delete(self, sprint_task_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == sprint_task_id,))


async def get_sprint_tasks_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> SprintTasksRepository:
    return SprintTasksRepository(session=session)
