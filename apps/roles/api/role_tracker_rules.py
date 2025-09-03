from typing import Annotated

from fastapi import APIRouter, Depends

from apps.roles.controllers.role_tracker_rules import (
    get_role_tracker_rule,
    get_role_tracker_rules,
    create_role_tracker_rule,
    update_role_tracker_rule,
    delete_role_tracker_rule
)
from apps.roles.schema.role_tracker_rules import (
    GetRoleTrackerRuleResponseSchema,
    GetRoleTrackerRulesResponseSchema,
    CreateRoleTrackerRuleRequestSchema,
    UpdateRoleTrackerRuleRequestSchema, GetRoleTrackerRulesQuerySchema,
)
from libs.routes import APIRoutes
from services.postgres.repositories.role_tracker_rules import (
    RoleTrackerRulesRepository,
    get_role_tracker_rules_repository
)

role_tracker_rules_router = APIRouter(
    prefix=APIRoutes.ROLE_TRACKER_RULES,
    tags=[APIRoutes.ROLE_TRACKER_RULES.as_tag()]
)


@role_tracker_rules_router.get('/{role_tracker_rule_id}', response_model=GetRoleTrackerRuleResponseSchema)
async def gget_role_tracker_rule_view(
        role_tracker_rule_id: int,
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await get_role_tracker_rule(role_tracker_rule_id, role_tracker_rules_repository)


@role_tracker_rules_router.get('', response_model=GetRoleTrackerRulesResponseSchema)
async def gget_role_tracker_rules_view(
        query: Annotated[GetRoleTrackerRulesQuerySchema, Depends(GetRoleTrackerRulesQuerySchema.as_query)],
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await get_role_tracker_rules(query, role_tracker_rules_repository)


@role_tracker_rules_router.post('', response_model=GetRoleTrackerRuleResponseSchema)
async def create_role_tracker_rule_view(
        request: CreateRoleTrackerRuleRequestSchema,
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await create_role_tracker_rule(request, role_tracker_rules_repository)


@role_tracker_rules_router.patch('/{role_tracker_rule_id}', response_model=GetRoleTrackerRuleResponseSchema)
async def update_role_tracker_rule_view(
        role_tracker_rule_id: int,
        request: UpdateRoleTrackerRuleRequestSchema,
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await update_role_tracker_rule(role_tracker_rule_id, request, role_tracker_rules_repository)


@role_tracker_rules_router.delete('/{role_tracker_rule_id}')
async def delete_role_tracker_rule_view(
        role_tracker_rule_id: int,
        role_tracker_rules_repository: Annotated[
            RoleTrackerRulesRepository,
            Depends(get_role_tracker_rules_repository)
        ]
):
    return await delete_role_tracker_rule(role_tracker_rule_id, role_tracker_rules_repository)
