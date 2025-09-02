from fastapi import APIRouter

from apps.roles.api.role_tracker_rules import role_tracker_rules_router
from apps.roles.api.roles import roles_router

roles_app_router = APIRouter()
roles_app_router.include_router(roles_router)
roles_app_router.include_router(role_tracker_rules_router)
