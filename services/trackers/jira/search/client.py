from config import settings
from libs.http.client.base import HTTPClient
from libs.http.client.handlers import HTTPClientError, handle_http_error
from services.trackers.jira.search.schema import JiraSearchRequestSchema, JiraSearchResponseSchema


class JiraSearchHTTPClientError(HTTPClientError):
    pass


class JiraSearchHTTPClient(HTTPClient):
    @handle_http_error(client='JiraSearchHTTPClient', exception=JiraSearchHTTPClientError)
    async def search_api(self, request: JiraSearchRequestSchema):
        return await self.post(
            f"/rest/api/{settings.jira.api_version}/search",
            json=request.model_dump(by_alias=True, exclude_none=True),
        )

    async def search_issues(self, keys: list[str]) -> JiraSearchResponseSchema:
        jql = f"key in ({','.join(keys)})"
        request = JiraSearchRequestSchema(jql=jql, max_results=len(keys))
        response = await self.search_api(request)
        return JiraSearchResponseSchema.model_validate_json(response.text)
