from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import RolesModel


class RolesRepository(BasePostgresRepository):
    model = RolesModel

    async def get_by_id_full(self, role_id: int) -> RolesModel:
        return await self.model.get(
            self.session,
            options=(selectinload(self.model.tracker_rules),),
            clause_filter=(self.model.id == role_id,)
        )

    async def filter_full(self) -> Sequence[RolesModel]:
        return await self.model.filter(
            self.session,
            options=(selectinload(self.model.tracker_rules),),
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
        )

    async def create(self, data: dict) -> RolesModel:
        return await self.model.create(self.session, **data)

    async def update(self, role_id: int, data: dict) -> RolesModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == role_id,), **data
        )

    async def delete(self, role_id: int) -> None:
        await self.model.delete(self.session, clause_filter=(self.model.id == role_id,))


async def get_roles_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> RolesRepository:
    return RolesRepository(session=session)
