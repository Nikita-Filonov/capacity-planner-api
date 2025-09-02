from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import ProjectSettingsModel


class ProjectSettingsRepository(BasePostgresRepository):
    model = ProjectSettingsModel

    async def get_by_project_id(self, project_id: int) -> ProjectSettingsModel:
        return await self.model.get(
            self.session,
            clause_filter=(self.model.project_id == project_id,)
        )

    async def create_default(self, project_id: int) -> ProjectSettingsModel:
        return await self.model.create(self.session, project_id=project_id)

    async def update(self, project_id: int, data: dict) -> ProjectSettingsModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.project_id == project_id,), **data
        )


async def get_project_settings_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> ProjectSettingsRepository:
    return ProjectSettingsRepository(session=session)
