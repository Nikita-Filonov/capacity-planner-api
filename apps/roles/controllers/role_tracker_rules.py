from fastapi import HTTPException, status

from apps.roles.schema.role_tracker_rules import (
    RoleTrackerRuleSchema,
    GetRoleTrackerRulesQuerySchema,
    GetRoleTrackerRuleResponseSchema,
    GetRoleTrackerRulesResponseSchema,
    CreateRoleTrackerRuleRequestSchema,
    UpdateRoleTrackerRuleRequestSchema
)
from services.postgres.repositories.role_tracker_rules import RoleTrackerRulesRepository


async def get_role_tracker_rule(
        role_tracker_rule_id: int,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetRoleTrackerRuleResponseSchema:
    rule = await role_tracker_rules_repository.get_by_id(role_tracker_rule_id)
    return GetRoleTrackerRuleResponseSchema(rule=RoleTrackerRuleSchema.model_validate(rule))


async def get_role_tracker_rules(
        query: GetRoleTrackerRulesQuerySchema,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetRoleTrackerRulesResponseSchema:
    rules = await role_tracker_rules_repository.filter(role_id=query.role_id)
    return GetRoleTrackerRulesResponseSchema(
        rules=[RoleTrackerRuleSchema.model_validate(rule) for rule in rules]
    )


async def create_role_tracker_rule(
        request: CreateRoleTrackerRuleRequestSchema,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetRoleTrackerRuleResponseSchema:
    rule = await role_tracker_rules_repository.get(
        role_id=request.role_id,
        tracker=request.tracker,
        tracker_field_type=request.tracker_field_type,
        tracker_project_id=request.tracker_project_id,
        tracker_issue_type_id=request.tracker_issue_type_id
    )
    if rule:
        raise HTTPException(
            detail=(
                f'Role tracker rule already exists: '
                f'{request.tracker} → {request.tracker_project_key} → '
                f'{request.tracker_issue_type_key} → {request.tracker_field_type}'
            ),
            status_code=status.HTTP_409_CONFLICT,
        )

    rule = await role_tracker_rules_repository.create(request.model_dump())
    return GetRoleTrackerRuleResponseSchema(rule=RoleTrackerRuleSchema.model_validate(rule))


async def update_role_tracker_rule(
        role_tracker_rule_id: int,
        request: UpdateRoleTrackerRuleRequestSchema,
        role_tracker_rules_repository: RoleTrackerRulesRepository
) -> GetRoleTrackerRuleResponseSchema:
    rule = await role_tracker_rules_repository.update(role_tracker_rule_id, request.model_dump(exclude_unset=True))
    return GetRoleTrackerRuleResponseSchema(rule=RoleTrackerRuleSchema.model_validate(rule))


async def delete_role_tracker_rule(
        role_tracker_rule_id: int,
        role_tracker_rules_repository: RoleTrackerRulesRepository
):
    await role_tracker_rules_repository.delete(role_tracker_rule_id)
