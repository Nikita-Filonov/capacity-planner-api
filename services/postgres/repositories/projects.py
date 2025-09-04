from typing import Sequence

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import ProjectsModel


class ProjectsRepository(BasePostgresRepository):
    model = ProjectsModel

    async def get_by_id(self, project_id: int) -> ProjectsModel | None:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.id == project_id,), )

    async def filter(self) -> Sequence[ProjectsModel]:
        async with self.session_read() as session:
            return await self.model.filter(session, order_by=(self.model.created_at.desc(), self.model.id.desc()), )

    async def create(self, data: dict) -> ProjectsModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, project_id: int, data: dict) -> ProjectsModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == project_id,), **data)

    async def delete(self, project_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == project_id,), )


def get_projects_repository() -> ProjectsRepository:
    return ProjectsRepository(session_factory=postgres_session_factory)
