from pydantic import BaseModel, ConfigDict, Field

from services.trackers.jira.schema import JiraIssueSchema
from services.trackers.jira.types import JiraIssueField


class JiraSearchRequestSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    jql: str
    fields: list[JiraIssueField] | None = None
    expand: list[str] | None = None
    start_at: int = Field(default=0, alias="startAt")
    max_results: int = Field(default=100, alias="maxResults")


class JiraSearchResponseSchema(BaseModel):
    total: int
    issues: list[JiraIssueSchema]
    start_at: int = Field(alias="startAt")
    max_results: int = Field(alias="maxResults")
