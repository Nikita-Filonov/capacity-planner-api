from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import ProjectSettingsModel


class ProjectSettingsRepository(BasePostgresRepository):
    model = ProjectSettingsModel

    async def get_by_project_id(self, project_id: int) -> ProjectSettingsModel:
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.project_id == project_id,))

    async def create_default(self, project_id: int) -> ProjectSettingsModel:
        async with self.session_write() as session:
            return await self.model.create(session, project_id=project_id)

    async def update(self, project_id: int, data: dict) -> ProjectSettingsModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.project_id == project_id,), **data)


async def get_project_settings_repository() -> ProjectSettingsRepository:
    return ProjectSettingsRepository(session_factory=postgres_session_factory)
