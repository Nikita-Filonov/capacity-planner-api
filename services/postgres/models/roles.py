from typing import TYPE_CHECKING

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import UsersModel, RoleTrackerRulesModel


class RolesModel(BaseModel):
    __tablename__ = "roles"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    name: Mapped[str] = Column(String(50), unique=True, nullable=False)
    hours_per_day: Mapped[int] = Column(Integer, nullable=False, default=8)
    adjustment_hours_per_sprint: Mapped[int] = Column(Integer, nullable=False, default=0)

    users: Mapped[list["UsersModel"]] = relationship("UsersModel", back_populates="role")

    tracker_rules: Mapped[list["RoleTrackerRulesModel"]] = relationship(
        "RoleTrackerRulesModel",
        cascade="all, delete-orphan",
        back_populates="role",
        passive_deletes=True,
    )
