from config import settings
from libs.http.client.base import HTTPClient
from libs.http.client.handlers import HTTPClientError, handle_http_error
from services.trackers.jira.search.schema import JiraSearchRequestSchema, JiraSearchResponseSchema
from services.trackers.jira.tools import build_jira_jql
from services.trackers.jira.types import JiraIssueField


class JiraSearchHTTPClientError(HTTPClientError):
    pass


class JiraSearchHTTPClient(HTTPClient):
    @handle_http_error(client='JiraSearchHTTPClient', exception=JiraSearchHTTPClientError)
    async def search_api(self, request: JiraSearchRequestSchema):
        return await self.post(
            f"/rest/api/{settings.jira.api_version}/search/jql",
            json=request.model_dump(by_alias=True, exclude_none=True),
        )

    async def search_issues(
            self,
            fields: list[JiraIssueField],
            sprint_id: str,
            project_id: str,
            issue_type_ids: list[str],
    ) -> JiraSearchResponseSchema:
        jql = build_jira_jql(
            sprint_id=sprint_id,
            project_id=project_id,
            issue_type_ids=issue_type_ids
        )
        request = JiraSearchRequestSchema(
            jql=jql,
            fields=["summary", "project", "issuetype", "assignee", *fields],
            max_results=500,
        )

        response = await self.search_api(request)
        return JiraSearchResponseSchema.model_validate_json(response.text)
