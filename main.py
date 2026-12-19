from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from fastapi.staticfiles import StaticFiles

from apps.projects.api import projects_app_router
from apps.roles.api import roles_app_router
from apps.sprints.api import sprints_app_router
from apps.users.api import users_app_router
from config import settings

app = FastAPI(title=settings.app_name, docs_url=None, redoc_url=None)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_app_router, prefix="/api/v1")
app.include_router(roles_app_router, prefix="/api/v1")
app.include_router(sprints_app_router, prefix="/api/v1")
app.include_router(projects_app_router, prefix="/api/v1")


@app.get("/alive", include_in_schema=False)
def alive():
    return {"status": "ok"}


@app.get("/ready", include_in_schema=False)
def ready():
    return {"status": "ok"}


@app.get("/docs", include_in_schema=False)
def docs_view():
    return get_swagger_ui_html(
        title=settings.app_name,
        openapi_url="/openapi.json",
        swagger_favicon_url=settings.app_logo_path
    )


@app.get("/redoc", include_in_schema=False)
def redoc_view():
    return get_redoc_html(
        title=settings.app_name,
        openapi_url="/openapi.json",
        redoc_favicon_url=settings.app_logo_path
    )
