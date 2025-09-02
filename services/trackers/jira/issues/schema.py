from typing import Any, Self

from pydantic import BaseModel, Field, ConfigDict

from services.trackers.jira.schema import JiraAccountRefSchema
from services.trackers.jira.types import JiraIssueField


class JiraUpdateIssueRequestSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    fields: dict[JiraIssueField, Any] = Field(default_factory=dict)
    update: dict[str, Any] | None = None

    def set_float_field(self, key: JiraIssueField, value: float) -> Self:
        self.fields[key] = value
        return self

    def set_account_field(self, key: JiraIssueField, value: JiraAccountRefSchema) -> Self:
        self.fields[key] = value
        return self
