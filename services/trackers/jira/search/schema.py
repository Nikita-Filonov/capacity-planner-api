from pydantic import BaseModel, ConfigDict, Field

from services.trackers.jira.schema import JiraIssueSchema
from services.trackers.jira.types import JiraIssueField


class JiraSearchRequestSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    jql: str
    fields: list[JiraIssueField] | None = None
    expand: list[str] | None = None
    properties: list[str] | None = None
    max_results: int = Field(default=100, alias="maxResults")
    fields_by_keys: bool | None = Field(default=None, alias="fieldsByKeys")
    next_page_token: str | None = Field(default=None, alias="nextPageToken")


class JiraSearchResponseSchema(BaseModel):
    issues: list[JiraIssueSchema]
    is_last: bool = Field(alias="isLast")
    next_page_token: str | None = Field(default=None, alias="nextPageToken")
