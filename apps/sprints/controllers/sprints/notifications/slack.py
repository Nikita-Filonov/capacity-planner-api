from collections import defaultdict
from typing import Sequence

from apps.projects.schema.project_settings import ProjectSettingsSchema
from apps.projects.schema.projects import ProjectSchema
from apps.sprints.controllers.sprints.capacity import build_sprint_capacity_response
from apps.sprints.schema.sprint_tasks.base import SprintTaskSchema
from apps.sprints.schema.sprints.base import FullSprintSchema
from apps.sprints.schema.sprints.notifications import PublishSprintCapacityReportRequestSchema
from services.postgres.models import SprintTasksModel
from services.postgres.repositories.project_settings import ProjectSettingsRepository
from services.postgres.repositories.projects import ProjectsRepository
from services.postgres.repositories.sprint_tasks import SprintTasksRepository
from services.postgres.repositories.sprints import SprintsRepository
from services.slack.client.base import SlackHTTPClient
from services.slack.templates.sprint_capacity_report.builder import SprintCapacityReportBuilder


def group_sprint_tasks_by_user(tasks: Sequence[SprintTasksModel]) -> dict[int, list[SprintTaskSchema]]:
    tasks_by_user: dict[int, list[SprintTaskSchema]] = defaultdict(list)
    for task in sorted(tasks, key=lambda t: t.key):
        tasks_by_user[task.user_id].append(SprintTaskSchema.model_validate(task))

    return tasks_by_user


async def publish_sprint_capacity_report_to_slack(
        sprint_id: int,
        request: PublishSprintCapacityReportRequestSchema,
        slack_http_client: SlackHTTPClient,
        sprints_repository: SprintsRepository,
        projects_repository: ProjectsRepository,
        sprint_tasks_repository: SprintTasksRepository,
        project_settings_repository: ProjectSettingsRepository
) -> None:
    sprint = await sprints_repository.get_by_id_full(sprint_id)
    project = await projects_repository.get_by_id(sprint.project_id)
    sprint_tasks = await sprint_tasks_repository.filter(sprint_id=sprint_id)
    project_settings = await project_settings_repository.get_by_project_id(sprint.project_id)

    sprint_capacity = build_sprint_capacity_response(sprint)
    sprint_tasks_by_user = group_sprint_tasks_by_user(sprint_tasks)

    slack_report_builder = SprintCapacityReportBuilder(
        sprint=FullSprintSchema.model_validate(sprint),
        project=ProjectSchema.model_validate(project),
        total_capacity=sprint_capacity.total_sprint_capacity,
        project_settings=ProjectSettingsSchema.model_validate(project_settings),
        capacity_by_user=sprint_capacity.sprint_capacity_by_user,
        sprint_tasks_by_user=sprint_tasks_by_user
    )
    await slack_http_client.send_webhook_message(
        payload=slack_report_builder.build(),
        webhook_url=project_settings.slack_channel_webhook
    )
