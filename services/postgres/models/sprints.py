from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Integer, ForeignKey, Date, delete, Table
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import UsersModel, SprintTasksModel, ProjectsModel

sprint_users_table = Table(
    "sprint_users",
    BaseModel.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("sprint_id", Integer, ForeignKey("sprints.id", ondelete="CASCADE"), primary_key=True),
)


class SprintsModel(BaseModel):
    __tablename__ = "sprints"

    id: Mapped[int] = Column(Integer, nullable=False, primary_key=True, autoincrement=True)
    name: Mapped[str] = Column(String(100), nullable=False)
    end_date: Mapped[date] = Column(Date, nullable=False)
    start_date: Mapped[date] = Column(Date, nullable=False)

    # участники спринта
    users: Mapped[list["UsersModel"]] = relationship(
        "UsersModel",
        secondary="sprint_users",
        back_populates="sprints",
        passive_deletes=True
    )

    # все задачи в спринте
    tasks: Mapped[list["SprintTasksModel"]] = relationship(
        "SprintTasksModel",
        cascade="all, delete-orphan",
        back_populates="sprint",
        passive_deletes=True
    )

    project: Mapped["ProjectsModel"] = relationship("ProjectsModel")
    project_id: Mapped[int] = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False
    )

    @classmethod
    async def set_users(cls, session: AsyncSession, sprint_id: int, users: list[int]) -> None:
        target_users = list(set(users))

        if target_users:
            await session.execute(
                delete(sprint_users_table)
                .where(
                    sprint_users_table.c.sprint_id == sprint_id,
                    sprint_users_table.c.user_id.notin_(target_users),
                )
            )

            rows = [{"sprint_id": sprint_id, "user_id": user} for user in target_users]
            await session.execute(
                insert(sprint_users_table)
                .values(rows)
                .on_conflict_do_nothing()
            )

        if not target_users:
            await session.execute(
                delete(sprint_users_table)
                .where(sprint_users_table.c.sprint_id == sprint_id)
            )

        await session.commit()
