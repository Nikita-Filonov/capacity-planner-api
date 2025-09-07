from fastapi import HTTPException, status

from apps.sprints.controllers.sprints.notifications.slack import publish_sprint_capacity_report_to_slack
from apps.sprints.schema.sprints.notifications import PublishSprintCapacityReportRequestSchema
from libs.constants.notification_channel import NotificationChannel
from services.postgres.repositories.project_settings import ProjectSettingsRepository
from services.postgres.repositories.projects import ProjectsRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.postgres.repositories.sprints import SprintsRepository
from services.slack.client.base import SlackHTTPClient


async def publish_sprint_capacity_report(
        sprint_id: int,
        request: PublishSprintCapacityReportRequestSchema,
        slack_http_client: SlackHTTPClient,
        sprints_repository: SprintsRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        project_settings_repository: ProjectSettingsRepository
) -> None:
    match request.channel:
        case NotificationChannel.SLACK:
            await publish_sprint_capacity_report_to_slack(
                sprint_id=sprint_id,
                slack_http_client=slack_http_client,
                sprints_repository=sprints_repository,
                projects_repository=projects_repository,
                sprint_tasks_repository=sprint_tasks_repository,
                project_settings_repository=project_settings_repository
            )
        case _:
            raise HTTPException(
                detail=f'Unsupported notification channel "{request.channel}"',
                status_code=status.HTTP_400_BAD_REQUEST,
            )
