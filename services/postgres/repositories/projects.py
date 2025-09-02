from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import ProjectsModel


class ProjectsRepository(BasePostgresRepository):
    model = ProjectsModel

    async def get_by_id(self, project_id: int) -> ProjectsModel:
        return await self.model.get(
            self.session,
            clause_filter=(self.model.id == project_id,)
        )

    async def filter(self) -> Sequence[ProjectsModel]:
        return await self.model.filter(
            self.session,
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
        )

    async def create(self, data: dict) -> ProjectsModel:
        return await self.model.create(self.session, **data)

    async def update(self, project_id: int, data: dict) -> ProjectsModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == project_id,), **data
        )

    async def delete(self, project_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == project_id,))


async def get_projects_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> ProjectsRepository:
    return ProjectsRepository(session=session)
