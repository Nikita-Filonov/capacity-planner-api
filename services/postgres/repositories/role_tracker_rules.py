from typing import Annotated, Sequence

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from libs.constants.tracker import Tracker, TrackerFieldType
from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import get_postgres_session
from services.postgres.models import RoleTrackerRulesModel


class RoleTrackerRulesRepository(BasePostgresRepository):
    model = RoleTrackerRulesModel

    async def get(
            self,
            role_id: int,
            tracker: str,
            tracker_field_type: str,
            tracker_project_id: str,
            tracker_issue_type_id: str
    ) -> RoleTrackerRulesModel | None:
        return await self.model.get(
            self.session,
            clause_filter=(
                self.model.role_id == role_id,
                self.model.tracker == tracker,
                self.model.tracker_field_type == tracker_field_type,
                self.model.tracker_project_id == tracker_project_id,
                self.model.tracker_issue_type_id == tracker_issue_type_id
            )
        )

    async def get_jira_assignee(
            self,
            role_id: int,
            tracker_project_id: str,
            tracker_issue_type_id: str
    ) -> RoleTrackerRulesModel | None:
        return await self.get(
            role_id=role_id,
            tracker=Tracker.JIRA,
            tracker_field_type=TrackerFieldType.ASSIGNEE,
            tracker_project_id=tracker_project_id,
            tracker_issue_type_id=tracker_issue_type_id
        )

    async def get_jira_estimate(
            self,
            role_id: int,
            tracker_project_id: str,
            tracker_issue_type_id: str
    ) -> RoleTrackerRulesModel | None:
        return await self.get(
            role_id=role_id,
            tracker=Tracker.JIRA,
            tracker_field_type=TrackerFieldType.ESTIMATE,
            tracker_project_id=tracker_project_id,
            tracker_issue_type_id=tracker_issue_type_id
        )

    async def get_by_id(self, role_tracker_rule_id: int) -> RoleTrackerRulesModel | None:
        return await self.model.get(self.session, clause_filter=(self.model.id == role_tracker_rule_id,))

    async def filter(self, role_id: int) -> Sequence[RoleTrackerRulesModel]:
        return await self.model.filter(
            self.session,
            order_by=(self.model.created_at.desc(), self.model.id.desc(),),
            clause_filter=(self.model.role_id == role_id,)
        )

    async def create(self, data: dict) -> RoleTrackerRulesModel:
        return await self.model.create(self.session, **data)

    async def update(self, role_tracker_rule_id: int, data: dict) -> RoleTrackerRulesModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.id == role_tracker_rule_id,), **data
        )

    async def delete(self, role_tracker_rule_id: int):
        await self.model.delete(
            self.session, clause_filter=(self.model.id == role_tracker_rule_id,)
        )


async def get_role_tracker_rules_repository(
        session: Annotated[AsyncSession, Depends(get_postgres_session)]
) -> RoleTrackerRulesRepository:
    return RoleTrackerRulesRepository(session=session)
