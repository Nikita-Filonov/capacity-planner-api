from fastapi import APIRouter

from apps.projects.api.project_settings import project_settings_router
from apps.projects.api.projects import projects_router

projects_app_router = APIRouter()
projects_app_router.include_router(projects_router)
projects_app_router.include_router(project_settings_router)
