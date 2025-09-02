from sqlalchemy import Column, Integer, String, JSON, ForeignKey, text
from sqlalchemy.orm import Mapped

from services.postgres.models.base import BaseModel


class ProjectSettingsModel(BaseModel):
    __tablename__ = "project_settings"

    slack_mentions: Mapped[list[str]] = Column(
        JSON,
        default=list,
        nullable=False,
        server_default=text("'[]'::jsonb")
    )
    slack_channel_webhook: Mapped[str] = Column(String(300), nullable=True)

    project_id: Mapped[int] = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True
    )
