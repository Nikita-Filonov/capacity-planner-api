from httpx import Response

from config import settings
from libs.http.client.base import HTTPClient
from libs.http.client.handlers import HTTPClientError, handle_http_error
from services.trackers.jira.issues.schema import JiraUpdateIssueRequestSchema
from services.trackers.jira.schema import JiraIssueSchema


class JiraIssuesHTTPClientError(HTTPClientError):
    pass


class JiraIssuesHTTPClient(HTTPClient):
    @handle_http_error(client='JiraIssuesHTTPClient', exception=JiraIssuesHTTPClientError)
    async def get_issue_api(self, key: str) -> Response:
        return await self.get(f"/rest/api/{settings.jira.api_version}/issue/{key}")

    @handle_http_error(client='JiraIssuesHTTPClient', exception=JiraIssuesHTTPClientError)
    async def update_issue_api(self, key: str, request: JiraUpdateIssueRequestSchema) -> Response:
        return await self.put(
            f"/rest/api/{settings.jira.api_version}/issue/{key}",
            json=request.model_dump(by_alias=True, exclude_none=True),
        )

    async def get_issue(self, key: str) -> JiraIssueSchema:
        response = await self.get_issue_api(key)
        return JiraIssueSchema.model_validate_json(response.text)
