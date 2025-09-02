from fastapi import APIRouter

from apps.sprints.api.sprint_tasks import sprint_tasks_router
from apps.sprints.api.sprints import sprints_router

sprints_app_router = APIRouter()
sprints_app_router.include_router(sprints_router)
sprints_app_router.include_router(sprint_tasks_router)
