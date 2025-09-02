from pydantic import HttpUrl

from libs.schema.base import BaseSchema


class ProjectSettingsSchema(BaseSchema):
    project_id: int
    slack_mentions: list[str]
    slack_channel_webhook: HttpUrl | None


class UpdateProjectSettingsRequestSchema(BaseSchema):
    slack_mentions: list[str] | None = None
    slack_channel_webhook: HttpUrl | None = None


class GetProjectSettingsResponseSchema(BaseSchema):
    settings: ProjectSettingsSchema
