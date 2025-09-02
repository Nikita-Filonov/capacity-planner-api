from pydantic import computed_field

from libs.constants.time_unit import TimeUnit
from libs.schema.base import BaseSchema


class SprintCapacitySchema(BaseSchema):
    plan: float
    fact: float
    units: TimeUnit = TimeUnit.HOURS

    @computed_field
    @property
    def delta(self) -> float:
        return self.fact - self.plan

    @computed_field
    @property
    def utilization(self) -> float | None:
        return None if self.plan == 0 else self.fact / self.plan


class GetSprintCapacityResponseSchema(BaseSchema):
    total_sprint_capacity: SprintCapacitySchema
    sprint_capacity_by_user: dict[int, SprintCapacitySchema]
