from typing import Sequence

from libs.constants.tracker import Tracker, TrackerFieldType
from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import RoleTrackerRulesModel


class RoleTrackerRulesRepository(BasePostgresRepository):
    model = RoleTrackerRulesModel

    async def get(
            self,
            role_id: int,
            tracker: Tracker,
            tracker_field_type: str,
            tracker_project_id: str,
            tracker_issue_type_id: str
    ) -> RoleTrackerRulesModel | None:
        async with self.session_read() as session:
            return await self.model.get(
                session,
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
        async with self.session_read() as session:
            return await self.model.get(session, clause_filter=(self.model.id == role_tracker_rule_id,))

    async def filter(
            self,
            tracker: Tracker | None = None,
            role_id: int | None = None,
            role_ids: list[int] | None = None,
            tracker_project_id: str | None = None,
    ) -> Sequence[RoleTrackerRulesModel]:
        filters = ()
        if tracker:
            filters += (self.model.tracker == tracker,)

        if role_id:
            filters += (self.model.role_id == role_id,)

        if role_ids:
            filters += (self.model.role_id.in_(role_ids),)

        if tracker_project_id:
            filters += (self.model.tracker_project_id == tracker_project_id,)

        async with self.session_read() as session:
            return await self.model.filter(
                session,
                order_by=(self.model.created_at.desc(), self.model.id.desc(),),
                clause_filter=filters
            )

    async def filter_for_jira(
            self,
            role_ids: list[int] | None = None,
            tracker_project_id: str | None = None,
    ) -> Sequence[RoleTrackerRulesModel]:
        return await self.filter(
            tracker=Tracker.JIRA,
            role_ids=role_ids,
            tracker_project_id=tracker_project_id
        )

    async def create(self, data: dict) -> RoleTrackerRulesModel:
        async with self.session_write() as session:
            return await self.model.create(session, **data)

    async def update(self, role_tracker_rule_id: int, data: dict) -> RoleTrackerRulesModel:
        async with self.session_write() as session:
            return await self.model.update(
                session, clause_filter=(self.model.id == role_tracker_rule_id,), **data
            )

    async def delete(self, role_tracker_rule_id: int):
        async with self.session_write() as session:
            await self.model.delete(
                session, clause_filter=(self.model.id == role_tracker_rule_id,)
            )


def get_role_tracker_rules_repository() -> RoleTrackerRulesRepository:
    return RoleTrackerRulesRepository(session_factory=postgres_session_factory)
