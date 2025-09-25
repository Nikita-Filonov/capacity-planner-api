from typing import Sequence, TypedDict

from sqlalchemy.orm import selectinload

from libs.constants.time_unit import TimeUnit
from libs.constants.tracker import Tracker
from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import SprintTasksModel


class CreateSprintTaskDict(TypedDict):
    key: str
    name: str | None
    units: TimeUnit
    tracker: Tracker
    user_id: int
    estimate: float
    sprint_id: int
    important: bool


class UpdateSprintTaskDict(TypedDict, total=False):
    key: str
    name: str
    user_id: int
    estimate: float
    important: bool


class SprintTasksRepository(BasePostgresRepository):
    model = SprintTasksModel

    async def get(
            self,
            key: str,
            tracker: Tracker,
            user_id: int,
            sprint_id: int,
    ):
        async with self.session_read() as session:
            return await self.model.get(
                session,
                clause_filter=(
                    self.model.key == key,
                    self.model.tracker == tracker,
                    self.model.user_id == user_id,
                    self.model.sprint_id == sprint_id
                )
            )

    async def get_by_id_with_user(self, sprint_task_id: int) -> SprintTasksModel | None:
        async with self.session_read() as session:
            return await self.model.get(
                session,
                options=(selectinload(SprintTasksModel.user),),
                clause_filter=(self.model.id == sprint_task_id,)
            )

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

        async with self.session_read() as session:
            return await self.model.filter(
                session,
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

        async with self.session_read() as session:
            return await self.model.filter(
                session,
                options=(
                    selectinload(SprintTasksModel.user),
                    selectinload(SprintTasksModel.sprint),
                ),
                order_by=(self.model.created_at.desc(), self.model.id.desc(),),
                clause_filter=filters
            )

    async def create(self, data: CreateSprintTaskDict) -> SprintTasksModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, sprint_task_id: int, data: UpdateSprintTaskDict) -> SprintTasksModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == sprint_task_id,), **data)

    async def delete(self, sprint_task_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == sprint_task_id,))


async def get_sprint_tasks_repository() -> SprintTasksRepository:
    return SprintTasksRepository(session_factory=postgres_session_factory)
