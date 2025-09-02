from config import settings


def build_frontend_sprint_url(project_id: int, sprint_id: int) -> str:
    return f"{settings.app_url}/projects/{project_id}/sprints/{sprint_id}"
