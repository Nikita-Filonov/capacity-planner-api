from libs.schema.base import BaseSchema


class CloneSprintTasksRequestSchema(BaseSchema):
    source_user_id: int
    source_sprint_id: int
    destination_user_id: int
    destination_sprint_id: int
