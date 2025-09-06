from typing import Sequence

from libs.cache.client import CacheClient
from libs.cache.tools import build_cache_key
from libs.constants.tracker import Tracker, TrackerFieldType
from libs.postgres.repository import BasePostgresRepository
from services.postgres.client import postgres_session_factory
from services.postgres.models import RoleTrackerRulesModel

cache = CacheClient(ttl=60 * 30, none_ttl=60 * 3)


def build_role_tracker_rule_cache_key(
        role_id: int,
        tracker: Tracker,
        tracker_field_type: str,
        tracker_project_id: str,
        tracker_issue_type_id: str
) -> str:
    return build_cache_key([
        "role_tracker_rules",
        role_id,
        tracker,
        tracker_field_type,
        tracker_project_id,
        tracker_issue_type_id
    ])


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
        async def loader() -> RoleTrackerRulesModel | None:
            async with self.session_read() as session:
                return await self.model.get(
                    session,
                    clause_filter=(
                        self.model.role_id == role_id,
                        self.model.tracker == tracker,
                        self.model.tracker_field_type == tracker_field_type,
                        self.model.tracker_project_id == tracker_project_id,
                        self.model.tracker_issue_type_id == tracker_issue_type_id,
                    ),
                )

        cache_key = build_role_tracker_rule_cache_key(
            role_id=role_id,
            tracker=tracker,
            tracker_field_type=tracker_field_type,
            tracker_project_id=tracker_project_id,
            tracker_issue_type_id=tracker_issue_type_id
        )

        return await cache.get_or_set(cache_key, loader)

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
            result = await self.model.create(session, **data)

        cache_key = build_role_tracker_rule_cache_key(
            role_id=result.role_id,
            tracker=result.tracker,
            tracker_field_type=result.tracker_field_type,
            tracker_project_id=result.tracker_project_id,
            tracker_issue_type_id=result.tracker_issue_type_id
        )
        cache.set_now(cache_key, result)

        return result

    async def update(self, role_tracker_rule_id: int, data: dict) -> RoleTrackerRulesModel:
        async with self.session_write() as session:
            result = await self.model.update(
                session, clause_filter=(self.model.id == role_tracker_rule_id,), **data
            )

        cache_key = build_role_tracker_rule_cache_key(
            role_id=result.role_id,
            tracker=result.tracker,
            tracker_field_type=result.tracker_field_type,
            tracker_project_id=result.tracker_project_id,
            tracker_issue_type_id=result.tracker_issue_type_id
        )
        cache.set_now(cache_key, result)

        return result

    async def delete(self, role_tracker_rule_id: int):
        async with self.session_write() as session:
            result = await self.get_by_id(role_tracker_rule_id)
            if result:
                cache_key = build_role_tracker_rule_cache_key(
                    role_id=result.role_id,
                    tracker=result.tracker,
                    tracker_field_type=result.tracker_field_type,
                    tracker_project_id=result.tracker_project_id,
                    tracker_issue_type_id=result.tracker_issue_type_id
                )
                cache.delete(cache_key)

            await self.model.delete(
                session, clause_filter=(self.model.id == role_tracker_rule_id,)
            )


def get_role_tracker_rules_repository() -> RoleTrackerRulesRepository:
    return RoleTrackerRulesRepository(session_factory=postgres_session_factory)
