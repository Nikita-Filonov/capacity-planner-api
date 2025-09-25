from typing import Any

from pydantic import BaseModel, Field, ConfigDict

from services.trackers.jira.types import JiraIssueKey, JiraIssueField


class JiraAccountRefSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    account_id: str = Field(alias="accountId")


class JiraUserSchema(BaseModel):
    self: str
    account_id: str = Field(alias="accountId")
    display_name: str = Field(alias="displayName")
    email_address: str | None = Field(alias="emailAddress", default=None)


class JiraProjectSchema(BaseModel):
    id: str
    key: str
    name: str | None = None


class JiraIssueTypeSchema(BaseModel):
    id: str
    name: str
    subtask: bool | None = None


class JiraIssueSchema(BaseModel):
    id: str
    key: JiraIssueKey
    fields: dict[JiraIssueField, Any]

    def get_user_field(self, field: JiraIssueField) -> JiraUserSchema:
        raw = self.fields.get(field)
        if raw is None:
            raise ValueError(f'User field "{field}" not found or empty')

        return JiraUserSchema.model_validate(raw)

    def get_user_field_or_none(self, field: JiraIssueField) -> JiraUserSchema | None:
        try:
            return self.get_user_field(field)
        except ValueError:
            return None

    def get_float_field(self, field: JiraIssueField) -> float:
        raw = self.fields.get(field)
        if raw is None:
            raise ValueError(f'Float field "{field}" not found or empty')

        try:
            return float(raw)
        except (TypeError, ValueError):
            raise ValueError(f'Field "{field}" is not a float: {raw!r}')

    def get_float_field_or_none(self, field: JiraIssueField) -> float | None:
        try:
            return self.get_float_field(field)
        except ValueError:
            return None

    def get_project_field(self) -> JiraProjectSchema:
        raw = self.fields.get(JiraIssueField("project"))
        if raw is None:
            raise ValueError('Field "project" not found or invalid')

        return JiraProjectSchema.model_validate(raw)

    def get_summary_field(self) -> str:
        raw = self.fields.get(JiraIssueField("summary"))
        if raw is None:
            raise ValueError('Field "summary" not found or invalid')

        return raw

    def get_issue_type_field(self) -> JiraIssueTypeSchema:
        raw = self.fields.get(JiraIssueField("issuetype"))
        if raw is None:
            raise ValueError('Field "issuetype" not found or invalid')

        return JiraIssueTypeSchema.model_validate(raw)

    @property
    def project_id(self) -> str:
        return self.get_project_field().id

    @property
    def issue_type_id(self) -> str:
        return self.get_issue_type_field().id
