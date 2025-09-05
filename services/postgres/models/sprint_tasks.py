from typing import TYPE_CHECKING

from sqlalchemy import Column, String, Boolean, Integer, Float, ForeignKey, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import UsersModel, SprintsModel


class SprintTasksModel(BaseModel):
    __tablename__ = "sprint_tasks"

    id: Mapped[int] = Column(Integer, nullable=False, primary_key=True, autoincrement=True)
    key: Mapped[str] = Column(String(100), nullable=False)
    units: Mapped[str] = Column(String(20), nullable=False)
    tracker: Mapped[str] = Column(String(50), nullable=False)
    estimate: Mapped[float] = Column(Float, nullable=False)
    important: Mapped[bool] = Column(
        Boolean,
        default=False,
        nullable=False,
        server_default="false"
    )

    user: Mapped["UsersModel"] = relationship("UsersModel", back_populates="tasks")
    user_id: Mapped[int] = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    sprint: Mapped["SprintsModel"] = relationship("SprintsModel", back_populates="tasks")
    sprint_id: Mapped[int] = Column(
        Integer,
        ForeignKey("sprints.id", ondelete="CASCADE"),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "sprint_id", "user_id", "tracker", "key",
            name="uq_sprint_tasks",
        ),

        ForeignKeyConstraint(
            name="fkс_sprint_tasks",
            columns=["sprint_id", "user_id"],
            ondelete="CASCADE",  # если убрать юзера из спринта → таски удаляются
            refcolumns=["sprint_users.sprint_id", "sprint_users.user_id"],
        ),
    )
