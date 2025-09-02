from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Column, Integer, Date, String, ForeignKey
from sqlalchemy.orm import Mapped, relationship

from services.postgres.models.base import BaseModel

if TYPE_CHECKING:
    from services.postgres.models import UsersModel


class UserVacationsModel(BaseModel):
    __tablename__ = "user_vacations"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    reason: Mapped[str] = Column(String(50), nullable=True)
    end_date: Mapped[date] = Column(Date, nullable=False)
    start_date: Mapped[date] = Column(Date, nullable=False)

    user: Mapped["UsersModel"] = relationship("UsersModel", back_populates="vacations")
    user_id: Mapped[int] = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
