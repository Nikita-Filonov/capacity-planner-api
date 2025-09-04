from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import Mapped

from services.postgres.models.base import BaseModel


class ProjectsModel(BaseModel):
    __tablename__ = "projects"

    id: Mapped[int] = Column(Integer, nullable=False, primary_key=True, autoincrement=True)
    name: Mapped[str] = Column(String(100), nullable=False)
    tracker: Mapped[str] = Column(String(50), nullable=False)
    tracker_project_id: Mapped[str] = Column(String(20), nullable=False)
