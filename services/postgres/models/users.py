from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import (
        RolesModel,
        SprintsModel,
        SprintTasksModel,
        UserVacationsModel
    )


class UsersModel(BaseModel):
    __tablename__ = "users"

    id: Mapped[int] = Column(Integer, nullable=False, primary_key=True, autoincrement=True)
    slack_id: Mapped[str | None] = Column(String(100), unique=True, nullable=True)
    username: Mapped[str] = Column(String(100), nullable=False)
    jira_account_id: Mapped[str | None] = Column(String(100), unique=True, nullable=True)

    role: Mapped["RolesModel"] = relationship(
        "RolesModel",
        back_populates="users",
        passive_deletes=True
    )
    role_id: Mapped[int] = Column(
        Integer,
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False,
    )

    # все задачи пользователя (во всех спринтах)
    tasks: Mapped[list["SprintTasksModel"]] = relationship(
        "SprintTasksModel",
        back_populates="user"
    )

    # спринты, где участвует пользователь
    sprints: Mapped[list["SprintsModel"]] = relationship(
        "SprintsModel",
        secondary="sprint_users",
        back_populates="users"
    )

    vacations: Mapped[list["UserVacationsModel"]] = relationship(
        "UserVacationsModel",
        cascade="all, delete-orphan",
        back_populates="user",
        passive_deletes=True,
    )
