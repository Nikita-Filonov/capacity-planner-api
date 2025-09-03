from typing import TYPE_CHECKING

from sqlalchemy import Column, Integer, String, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import RolesModel


class RoleTrackerRulesModel(BaseModel):
    __tablename__ = "role_tracker_rules"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    tracker: Mapped[str] = Column(String(50), nullable=False)

    tracker_field_id: Mapped[str] = Column(String(100), nullable=False)
    tracker_field_type: Mapped[str] = Column(String(20), nullable=False)
    tracker_project_id: Mapped[str] = Column(String(100), nullable=False)
    tracker_project_key: Mapped[str] = Column(String(20), nullable=False)
    tracker_issue_type_id: Mapped[str] = Column(String(100), nullable=False)
    tracker_issue_type_key: Mapped[str] = Column(String(20), nullable=False)

    role: Mapped["RolesModel"] = relationship("RolesModel", back_populates="tracker_rules")
    role_id: Mapped[int] = Column(
        Integer,
        ForeignKey("roles.id", ondelete="CASCADE"),
        nullable=False
    )

    __table_args__ = (
        Index(
            "ix_project_tracker_rules",
            "role_id", "tracker", "tracker_field_type", "tracker_project_id", "tracker_issue_type_id"
        ),

        UniqueConstraint(
            "role_id", "tracker", "tracker_field_type", "tracker_project_id", "tracker_issue_type_id",
            name="uq_project_tracker_rules",
        ),
    )
