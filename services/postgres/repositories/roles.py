from typing import Sequence

from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import RolesModel


class RolesRepository(BasePostgresRepository):
    model = RolesModel

    async def get_by_id_full(self, role_id: int) -> RolesModel:
        async with self.session_read() as session:
            return await self.model.get(
                session,
                options=(selectinload(self.model.tracker_rules),),
                clause_filter=(self.model.id == role_id,)
            )

    async def filter_full(self) -> Sequence[RolesModel]:
        async with self.session_read() as session:
            return await self.model.filter(
                session,
                options=(selectinload(self.model.tracker_rules),),
                order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            )

    async def create(self, data: dict) -> RolesModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, role_id: int, data: dict) -> RolesModel:
        async with self.session_write() as session:
            return await self.model.update(session, clause_filter=(self.model.id == role_id,), **data)

    async def delete(self, role_id: int) -> None:
        async with self.session_write() as session:
            await self.model.delete(session, clause_filter=(self.model.id == role_id,))


async def get_roles_repository() -> RolesRepository:
    return RolesRepository(session_factory=postgres_session_factory)
