from datetime import datetime

from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import Mapped

from libs.postgres.mixin_model import MixinModel


class BaseModel(MixinModel):
    __abstract__ = True

    created_at: Mapped[datetime] = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = Column(
        DateTime(timezone=True),
        nullable=False,
        onupdate=func.now(),
        server_default=func.now(),
    )
